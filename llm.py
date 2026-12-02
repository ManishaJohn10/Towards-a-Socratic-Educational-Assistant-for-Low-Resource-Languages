"""Thin async LLM wrapper: anthropic | openai (any OpenAI-compatible endpoint, e.g. Gemini, vLLM) | mock."""
import asyncio
import json
import os
import random
import re


def extract_json(text):
    """Pull the first JSON object out of a model reply (tolerates ```json fences / stray text)."""
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b < 0:
        raise ValueError("no JSON object in reply")
    return json.loads(text[a:b + 1])


class LLM:
    def __init__(self, provider, model, temperature=1.0, max_tokens=12000, base_url=None):
        self.provider, self.model = provider, model
        self.temperature, self.max_tokens = temperature, max_tokens
        if provider == "anthropic":
            import anthropic  # pip install anthropic ; needs ANTHROPIC_API_KEY
            self.client = anthropic.AsyncAnthropic()
        elif provider == "openai":
            import openai  # pip install openai ; needs OPENAI_API_KEY (or key for your base_url)
            self.client = openai.AsyncOpenAI(base_url=base_url or os.environ.get("OPENAI_BASE_URL"))
        elif provider == "mock":
            self.client = None
        else:
            raise ValueError(provider)

    async def complete(self, system, user, temperature=None):
        t = self.temperature if temperature is None else temperature
        if self.provider == "anthropic":
            r = await self.client.messages.create(
                model=self.model, max_tokens=self.max_tokens, temperature=t,
                system=system, messages=[{"role": "user", "content": user}])
            return "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
        if self.provider == "openai":
            r = await self.client.chat.completions.create(
                model=self.model, temperature=t, max_tokens=self.max_tokens,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
            return r.choices[0].message.content
        return await mock_complete(system, user)

    async def complete_json(self, system, user, temperature=None, retries=3):
        last = None
        for attempt in range(retries):
            try:
                return extract_json(await self.complete(system, user, temperature))
            except Exception as e:  # rate limit, bad JSON, network ...
                last = e
                await asyncio.sleep(min(30, 2 ** attempt + random.random()))
        raise RuntimeError(f"LLM call failed after {retries} tries: {last}")


# --------------------------------------------------------------------------
# Mock provider: lets you test the whole pipeline offline. NOT real data.
# --------------------------------------------------------------------------
async def mock_complete(system, user):
    ml = "Malayalam" in system and "Write all student text" in system
    if "translate" in system.lower()[:80]:
        m = re.search(r"\{.*\}", user, re.S)
        d = json.loads(m.group(0))
        d["problem"] = "ഇത് ഒരു മോക്ക് പ്രശ്നമാണ്."
        for t in d["conversation"]:
            if t["speaker"] == "student":
                t["text"] = "ഇത് ഒരു മോക്ക് ഉത്തരമാണ്."
            else:
                t["response"] = "ഇത് ഒരു മോക്ക് ചോദ്യമാണോ?" if t["state"] != "Closing" else "ഇത് ഒരു മോക്ക് അവസാനമാണ്."
        return json.dumps(d, ensure_ascii=False)
    if "strict reviewer" in system:
        return json.dumps({"answer_revealed_early": False, "science_error": False, "science_error_note": "",
                           "tutor_follows_student": 4, "socratic_quality": 4, "malayalam_naturalness": 4,
                           "persona_followed": True, "notes": ""})
    n = random.randint(3, 5)
    mv = re.search(r"Variety token[^:]*: (\S+)", user)
    tag = (mv.group(1) if mv else str(random.random())).replace("-", " ")
    seed_txt = re.search(r"Sub-concept: (.*)", user)
    tag += " " + (seed_txt.group(1) if seed_txt else "")
    conv, k = [], 1
    s_txt = ("ഇത് ഒരു മോക്ക് ചോദ്യമാണ് " + "".join(chr(0x0D15 + (ord(c) % 30)) for c in tag) + ".") if ml else "This is a mock student turn " + tag + "."
    t_txt = "ഇത് ഒരു മോക്ക് ചോദ്യമാണോ?" if ml else "This is a mock tutor question?"
    for i in range(n):
        conv.append({"turn": k, "speaker": "student", "text": s_txt}); k += 1
        st = "Diagnosis" if i == 0 else ("Synthesis" if i == n - 1 else "Support")
        conv.append({"turn": k, "speaker": "tutor", "reasoning": "mock", "state": st, "response": t_txt}); k += 1
    conv.append({"turn": k, "speaker": "student", "text": s_txt}); k += 1
    conv.append({"turn": k, "speaker": "tutor", "reasoning": "mock", "state": "Closing",
                 "response": "ഇത് ഒരു മോക്ക് അവസാനം." if ml else "Mock closing."})
    if random.random() < 0.25:  # inject a flaw so validators have something to catch
        conv[1]["response"] = conv[1]["response"] + " And why? Really?"
    return json.dumps({"problem": ("മോക്ക് പ്രശ്നം " + s_txt) if ml else "mock problem " + tag, "solution": "mock", "key_answer": "mock", "conversation": conv},
                      ensure_ascii=False)
