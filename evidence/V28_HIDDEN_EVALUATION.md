# V28 Hidden Evaluation

Evaluation mode: official SWE-bench `test_patch` direct execution in isolated repository workspaces.

The evaluator used the frozen base commit, frozen candidate patch, and the official test patch from the cached SWE-bench Verified dataset. Test-patch SHA-256 values are recorded in the ledger. Docker was unavailable on the remote host, so repository-specific direct runners were used after environment recovery.

Valid candidate/task pairs: 10
Status counts: {'test_pass': 7, 'test_fail': 2, 'no_test_mapping': 1}

| Task | Model | Result | Runner |
|---|---|---|---|
| scikit-learn__scikit-learn-14141 | Gemma-4-31B-IT | test_pass | repaired repository-specific runner |
| sphinx-doc__sphinx-8621 | Gemma-4-31B-IT | test_pass | repaired repository-specific runner |
| sphinx-doc__sphinx-9281 | Gemma-4-31B-IT | test_pass | repaired repository-specific runner |
| sympy__sympy-15599 | Gemma-4-31B-IT | test_fail | repaired repository-specific runner |
| django__django-16255 | Qwen3.8-27B | test_pass | official_django_tests_runtests.py |
| pydata__xarray-6461 | Qwen3.8-27B | test_fail | repaired repository-specific runner |
| scikit-learn__scikit-learn-14710 | Qwen3.8-27B | test_pass | repaired repository-specific runner |
| scikit-learn__scikit-learn-25747 | Qwen3.8-27B | test_pass | python38_direct_module |
| sphinx-doc__sphinx-9230 | Qwen3.8-27B | test_pass | repaired repository-specific runner |
| sphinx-doc__sphinx-9711 | Qwen3.8-27B | no_test_mapping | repaired repository-specific runner |

The two assertion-level failures are retained as model/patch outcomes. The unmapped entry is excluded from pass-rate claims. No result is reported for the 440 candidate-generation patch failures.
