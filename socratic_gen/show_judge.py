import json, sys
sys.stdout.reconfigure(encoding="utf-8")
for l in open("out/p8_ok.jsonl", encoding="utf-8"):
    r = json.loads(l); j = r.get("judge", {})
    print(r["id"], "| leak:", j.get("answer_revealed_early"), "| sci_err:", j.get("science_error"),
          "| socratic:", j.get("socratic_quality"), "| follows:", j.get("tutor_follows_student"),
          "| ml:", j.get("malayalam_naturalness"), "| persona:", j.get("persona_followed"))
    if r["flags"]: print("    FLAGS:", r["flags"])
    if j.get("notes"): print("    NOTE:", j["notes"])
