def generate_report(goal, gap, plan, evaluation, reflection):
	"""
	Build a consolidated final report from all pipeline stages.
	"""
	return f"""
================ ORION RESEARCH REPORT ================

1) Goal Understanding
-------------------------------------------------------
{goal}

2) Identified Research Gap
-------------------------------------------------------
{gap}

3) Experimental Plan
-------------------------------------------------------
{plan}

4) Evaluation
-------------------------------------------------------
{evaluation}

5) Reflection
-------------------------------------------------------
{reflection}

=======================================================
""".strip()
