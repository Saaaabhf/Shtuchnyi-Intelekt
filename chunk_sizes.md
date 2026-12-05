| CHUNK_SIZE | Чанків | Середня довжина | Перший фрагмент з потрібної шпаргалки | Потрібна шпаргалка в топ-6 (з 6 фрагментів) | Середня найвища схожість |
|---|---|---|---|---|---|
| 500 | 951 | 384 | 4/5 | 26/30 | 0.668 |
| 1500 | 353 | 845 | 5/5 | 26/30 | 0.676 |
| 3000 | 283 | 1019 | 5/5 | 26/30 | 0.678 |

### CHUNK_SIZE = 500 (951 чанків)

| Запитання | Топ-1: шпаргалка > розділ | Схожість | Фрагментів з потрібної шпаргалки в топ-6 |
|---|---|---|---|
| Як безпечно зберігати паролі користувачів? | password-storage > Introduction | 0.674 | 3 |
| Які атрибути cookie сесії треба встановити? | session-management > Cookies > Cookie Name Prefixes | 0.697 | 6 |
| Як захиститися від SQL-ін'єкцій? | sql-injection > Hardening > Least Privilege | 0.716 | 6 |
| Чим пряма prompt injection відрізняється від непрямої? | llm-prompt-injection > Secure Implementation Pipeline | 0.644 | 6 |
| Які події безпеки треба записувати в журнал? | session-management > Session Attacks Detection > Logging Sessions Life Cycle: Monitoring Creation, Usage, and Destruction of Session IDs | 0.611 | 5 |

### CHUNK_SIZE = 1500 (353 чанків)

| Запитання | Топ-1: шпаргалка > розділ | Схожість | Фрагментів з потрібної шпаргалки в топ-6 |
|---|---|---|---|
| Як безпечно зберігати паролі користувачів? | password-storage > Introduction | 0.689 | 3 |
| Які атрибути cookie сесії треба встановити? | session-management > Cookies > Cookie Name Prefixes | 0.706 | 6 |
| Як захиститися від SQL-ін'єкцій? | sql-injection > Hardening > Least Privilege > Minimizing Application and OS Privileges | 0.734 | 6 |
| Чим пряма prompt injection відрізняється від непрямої? | llm-prompt-injection > Secure Implementation Pipeline | 0.634 | 6 |
| Які події безпеки треба записувати в журнал? | logging > Deployment and operation > Protection | 0.619 | 5 |

### CHUNK_SIZE = 3000 (283 чанків)

| Запитання | Топ-1: шпаргалка > розділ | Схожість | Фрагментів з потрібної шпаргалки в топ-6 |
|---|---|---|---|
| Як безпечно зберігати паролі користувачів? | password-storage > Introduction | 0.695 | 3 |
| Які атрибути cookie сесії треба встановити? | session-management > Cookies > Cookie Name Prefixes | 0.706 | 6 |
| Як захиститися від SQL-ін'єкцій? | sql-injection > Hardening > Least Privilege > Minimizing Application and OS Privileges | 0.734 | 6 |
| Чим пряма prompt injection відрізняється від непрямої? | llm-prompt-injection > Secure Implementation Pipeline | 0.634 | 6 |
| Які події безпеки треба записувати в журнал? | logging > Deployment and operation > Protection | 0.620 | 5 |
