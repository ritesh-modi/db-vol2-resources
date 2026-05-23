"""
Chapter 41, Listing 41.5 - Pre-seed a space with approved sample questions.

Extracted from the chapter generator script.

NOTE on the real Genie SDK shape (verified against databricks-sdk 0.110.0):
there is NO `w.genie.add_sample_questions(...)` method. Sample questions
go into TWO places in the `serialized_space` config, depending on whether
they're just suggested prompts or certified question→SQL pairs:

  * `config.sample_questions`       — short prompts that appear in the UI
                                       as "try asking…" chips. Each entry
                                       has an id + question (a string list).
  * `instructions.example_question_sqls` — certified question→SQL pairs the
                                            agent treats as gold examples
                                            when reasoning about similar
                                            questions. Each entry has id +
                                            question + sql (all string lists).
"""

from _setup_chapter import bootstrap
bootstrap()


import uuid

def _id(): return uuid.uuid4().hex   # 32-char lowercase hex (server-validated)

# 1) Suggested-prompt list — surfaces in the UI as click-to-ask chips.
sample_prompts = [
    {"id": _id(), "question": ["What was revenue by region last quarter?"]},
    {"id": _id(), "question": ["How many active customers do we have?"]},
    # ... 28 more covering the questions the team actually gets asked ...
]

# 2) Certified question→SQL pairs — the agent prefers these over fresh SQL
#    when a user's question is semantically close.
example_sqls = [
    {
        "id": _id(),
        "question": ["What was revenue by region last quarter?"],
        "sql": [
            "SELECT r.region_name, SUM(m.revenue) AS revenue "
            "FROM main_prod.retail.monthly_revenue m "
            "JOIN main_prod.retail.dim_region    r USING (region_id) "
            "WHERE m.month >= DATE_TRUNC('quarter', CURRENT_DATE() - INTERVAL 3 MONTHS) "
            "  AND m.month <  DATE_TRUNC('quarter', CURRENT_DATE()) "
            "GROUP BY r.region_name "
            "ORDER BY revenue DESC"
        ],
    },
    {
        "id": _id(),
        "question": ["How many active customers do we have?"],
        "sql": [
            "SELECT SUM(active_customers) AS active_customers "
            "FROM main_prod.retail.active_customers "
            "WHERE month = DATE_TRUNC('month', CURRENT_DATE())"
        ],
    },
    # ... 28 more covering the questions the team actually gets asked ...
]

# Then apply (preserving the alphabetical sort the server enforces on tables):
#   serialized["config"]["sample_questions"].extend(sample_prompts)
#   serialized["instructions"]["example_question_sqls"].extend(example_sqls)
#   w.genie.update_space(space_id=<id>, serialized_space=json.dumps(serialized))
