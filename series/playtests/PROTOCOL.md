# Play-test protocol

You are testing PAPERS, not code. Someone in your trade has been handed one or two of our papers and has a real job to do.
The papers are in a folder of their own. Read only the ones named in your brief, all the way through, before writing code.

Rules
- Do NOT look at any of our source code. If a paper is not enough to do the job, that is the most valuable thing you can tell us.
- Work only in your own folder. Python: python3 (numpy, scipy, torch, scikit-learn, matplotlib). Node is available. No network needed.
- Do not push, publish, or write anywhere else.
- Never pretend. If a number does not come out, report the number you got. A failed build with an exact reason is a success for us.
- Total effort: about 15 tool calls. Keep scripts short.

Steps
1. EXPLAIN. In 5 sentences for a colleague in your trade: what the paper gives you, and when NOT to use it.
2. VERIFY. Pick the two claims your job depends on most. Test each with your own code, written from the paper's text alone.
3. BUILD. Make the mock component in your brief. Measure it against the plain method your trade uses today.
4. USE IT WRONG ONCE. Try one tempting misuse and see whether the paper warned you.
5. REPORT, in this form:
   - Verdict: could you do the job from the paper alone? yes / partly / no
   - Numbers: a small table, yours against the paper's and against the plain method
   - STUCK: every place where you had to guess, reread or work something out. Quote the sentence, say what you needed instead
   - WRONG: anything that seems false, with evidence
   - MISSING: the one table, formula, constant, worked example or snippet that would have saved you the most time
   - What you would build next with it in your trade
