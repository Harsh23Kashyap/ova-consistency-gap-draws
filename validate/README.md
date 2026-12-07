# validate

validate_extension.py recomputes every reported number of run eval-1 from the raw rows without importing producer code, and plants 6 corruptions that it must reject. It writes results/extension-validation.json with exclusive create, so a repeat run needs that file moved first. Recorded result: 26 of 26 checks passed, 6 of 6 corruptions rejected.
