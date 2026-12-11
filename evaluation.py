import csv
from rag_pipeline import answer, NOT_FOUND
# (question, keyword expected in the answer; None = unanswerable)
Q=[("How many vacation and personal days does 37signals offer?","20"),
("How many local holidays are given each year?","11"),
("How often may employees take a sabbatical?","three"),
("How long is the paid sabbatical?","6"),
("In which months are 4-day work weeks used?","May"),
("Does the Apache license grant permission to use trademarks?","not"),
("On what warranty basis is the Work provided under the Apache license?","AS IS"),
("What happens to patent licenses if you start patent litigation over the Work?","terminate"),
("Must recipients of the Work be given a copy of the Apache license?","copy"),
("What is the minimum age to use GitHub according to the privacy statement?","13"),
("What is the CEO's annual salary?",None),
("What is the office dress code?",None),
("How much does a GitHub Enterprise seat cost?",None),
("How many weeks of notice must a landlord give a tenant?",None),
("What is the capital of France?",None)]
rows=[]
for q,key in Q:
    r=answer(q); found=r["answer"]!=NOT_FOUND
    ok=(not found) if key is None else (found and key.lower() in r["answer"].lower())
    rows.append([q,"answerable" if key else "unanswerable",r["answer"],
        "; ".join(f"{s['doc']} p.{s['page']}" for s in r["sources"]),r["mode"],ok,found and not ok,""])
with open("evaluation_results.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["question","type","answer","sources","mode","correct","hallucination","manual_review"]); w.writerows(rows)
given=sum(r[2]!=NOT_FOUND for r in rows); bad=sum(r[6] for r in rows)
print(f"Correct: {sum(r[5] for r in rows)}/15")
print(f"Hallucination rate (wrong answers / answers given): {bad}/{given} = {bad/max(given,1):.0%}")
print(f"Unanswerable questions answered anyway: {sum(r[6] for r in rows[10:])}/5")
print("Keyword scoring is approximate: check each row in evaluation_results.csv.")
