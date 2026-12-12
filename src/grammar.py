"""Грамматика учебного конфигурационного языка на Lark.

Зачем нужна: задаёт синтаксис, по которому parser.py строит дерево
разбора. Объявление имеет вид NAME = value ;, значение — число,
строка, массив или выражение.

Приоритет FUNC.2 выше, чем у NAME: имена max и concat зарезервированы
под функции, поэтому неизвестная функция ловится грамматикой с
указанием позиции.

Границы: здесь только синтаксис. Смысл узлов задаёт Builder в
parser.py, а типы значений и ошибки — model.py.
"""

GRAMMAR = r"""
start: statement+

statement: NAME "=" value ";"?

?value: number | string | array | expression

array: "{" [value ("," value)*] "}"

expression: "!" "(" expr ")"

?expr: term ("+" term)*

?term: number | string | NAME | call

call: FUNC "(" [expr ("," expr)*] ")"

number: NUMBER
string: STRING

COMMENT: /#[^\n]*/

FUNC.2: "max" | "concat"

NAME: /[_a-zA-Z][_a-zA-Z0-9]*/
NUMBER: /\d+\.\d*/
STRING: /@"[^"]*"/

%import common.WS
%ignore WS
%ignore COMMENT
"""
