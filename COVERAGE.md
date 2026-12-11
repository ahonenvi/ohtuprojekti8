# Testikattavuus

Mitattu 11.12.2026 komennolla `uv run pytest --cov --cov-report=term-missing`.
Mittaus sisältää haarakattavuuden ja rajautuu tuotantokoodiin (`src`, ilman testejä).

=============================== tests coverage================================
______________ coverage: platform win32, python 3.14.10-final-0 _______________

Name                Stmts   Miss Branch BrPart  Cover   Missing
---------------------------------------------------------------
src\doi.py             52      0     18      1    99%   71->66
src\export.py          12     10      4      0    12%   7-9, 20-29
src\keys.py            34      3     14      2    85%   40-41, 53
src\main.py           215     13     96     10    93%   25, 28, 48, 56, 60, 161-162, 173, 176, 179, 267, 310->309, 354, 358
src\storage.py         16      0      2      0   100%
src\validation.py      30      2     16      2    91%   58, 61
---------------------------------------------------------------
TOTAL                 359     28    150     15    90%
Coverage HTML written to dir htmlcov

## Havainnot

- Ydintoiminnot on testattu hyvin.
- Heikoimmin katettu on src/export.py ja siinä on vain 12% testikattavuus

## Raportin uusiminen

    uv run pytest --cov --cov-report=term-missing
    uv run pytest --cov --cov-report=html
