# JSONL ID Check

Report both the first and later line numbers when an ID repeats in a JSON Lines file. This avoids searching a long fixture by hand, even when several rows repeat the same key.

```sh
python jsonl_id_check.py cases/qa.jsonl --ignore-case
python -m unittest -v
```

For IDs `Q-1`, `q-1`, `Q-1` on lines 1, 3, and 4, the example reports conflicts at 3 and 4 with line 1 as the original. Blank lines do not count as records but retain their physical line numbers. Default comparison is exact; `--ignore-case` uses Python's lowercase comparison. Use `--field` to select another top-level string key.

Output is a JSON list of conflicts in file order. Exit codes: 0 no duplicates, 1 duplicates, 2 invalid input. The tool reads one UTF-8 file and does not modify it. It checks identifiers, not the surrounding application's schema. Requires Python 3, no dependencies.
