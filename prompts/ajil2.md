# Ажил 2. Хэрэгжүүлэлт болон спецификацид тулгуурласан тест

- Огноо — 2026-12-14
- Туслах — Codex (`validator_tests` агент)
- Загвар — GPT-6.2-sol

## Өгсөн prompt

```text
You are one of two explicitly required independent Codex assistants for Lab14. In D:\turshilt\lab14\lab14-ai-qa, FIRST generate tests_ai_code_only/test_validators.py from implementation-only of validators.py (use PowerShell Get-Content | Select-Object -Skip 20 as appropriate, check without reading docstring). THEN read entire validators.py and generate tests_ai/test_validators.py from docstring as oracle, with three real failing bug categories plus ambiguous a@.com and case-insensitive test.com represented, and include password boundaries. Record actual prompts/work and key answers in prompts/ajil2.md, model GPT-6.2-sol, assistant Codex agent validator_tests and date 2026-12-14 honestly. Do not edit validators.py, run tests, or commit; I run before/after and make decisions.
```

## 1. Зөвхөн хэрэгжүүлэлтийг өгсөн үе

Туслах `Get-Content -LiteralPath .\validators.py | Select-Object -Skip 20` командаар хоёр функцийн хэрэгжүүлэлтийг авч, `tests_ai_code_only/test_validators.py`-г бичсэн. Тестийн файл үүссэний дараа `validators.py`-г бүтнээр нь уншсан.

Кодын дагуу `@` тэмдэгт байхгүй эсвэл мөр `@test.com`-оор төгссөн үед `False` гэж хүлээв. Хоосон локал хэсэг, давхар `@`, цэггүй домэйн, том үсгээр бичсэн `TEST.COM` бүхий жишээ тус бүрт `True` гэж хүлээв. Нууц үгийн тестэд 0, 7, 8, 8-аас дээш урт болон үсэг, цифр, тэмдэгтийн хослолуудыг шалгав.

## 2. Docstring-ийг өгсөн үе

Туслах `Get-Content -LiteralPath .\validators.py -Encoding UTF8` командаар модулийг бүтнээр нь уншиж, `tests_ai/test_validators.py`-ийн хүлээгдэх утгуудыг docstring-д заасан дүрмээр тогтоов.

| Оролт | Анхны хэрэгжүүлэлтийн утга | Тестийн хүлээгдэх утга | Үндэслэл |
| --- | --- | --- | --- |
| `a@@b.co` | `True` | `False` | Яг нэг `@` шаардана. |
| `a.b@localhost` | `True` | `False` | Цэг нь `@`-ийн дараах хэсэгт байх ёстой. |
| `@b.co` | `True` | `False` | `@`-ийн өмнөх хэсэг хоосон байж болохгүй. |
| `a@.com` | `True` | `True` | Docstring домэйнд цэг шаардаж, цэгийн байрлал буюу домэйны хэсэг бүрийн бүтцийг тодорхойлоогүй. |
| `a@TeSt.CoM` | `True` | `False` | Хориглосон домэйныг DNS нэрийн том, жижиг үсэг ялгахгүй зарчмаар харьцуулахаар тайлбарлав. Docstring энэ харьцуулалтыг тусгайлан заагаагүй. |

Туслах гурван тодорхой зөрчил дээр нэмээд домэйны үсгийн тухай тайлбараас нэг уналт гарна гэж тооцсоноо үндсэн агентэд мэдэгдсэн. Үндсэн агент дөрвөн тохиолдлыг шалгаж, үсгийн тухай шийдвэрийг баримтжуулахаар зөвшөөрсөн.

Нууц үгийн хувьд үсэг, цифртэй 7 тэмдэгтийг `weak`, 8 болон 9 тэмдэгтийг `strong` гэж шалгав. 8 тэмдэгттэй, дан үсэг, дан цифр, дан тусгай тэмдэгт агуулсан жишээнүүдэд `medium` гэж хүлээв.

Хүснэгтийн анхны утгыг туслах кодоос уншиж тогтоосон. Тестийн бодит ажиллуулалтыг үндсэн агент хариуцсан.
