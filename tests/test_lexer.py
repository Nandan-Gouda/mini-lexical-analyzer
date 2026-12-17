import unittest

from lexer import tokenize


class TokenizeTests(unittest.TestCase):
    def test_keywords_identifiers_and_builtin_functions_are_separate(self):
        tokens, errors = tokenize("if value == 3:\n    print(value)")
        self.assertEqual(errors, [])
        self.assertEqual(
            [(token.lexeme, token.token_type, token.line) for token in tokens],
            [
                ("if", "Keyword", 1),
                ("value", "Identifier", 1),
                ("==", "Operator", 1),
                ("3", "Integer", 1),
                (":", "Delimiter", 1),
                ("print", "Built-in Function", 2),
                ("(", "Delimiter", 2),
                ("value", "Identifier", 2),
                (")", "Delimiter", 2),
            ],
        )

    def test_longest_match_operators(self):
        tokens, errors = tokenize("a == b != c >= d <= e // 2 ** 3")
        self.assertEqual(errors, [])
        self.assertEqual(
            [token.lexeme for token in tokens if token.token_type == "Operator"],
            ["==", "!=", ">=", "<=", "//", "**"],
        )

    def test_float_integer_string_comment_and_line_numbers(self):
        tokens, errors = tokenize('amount = 2.5\nlabel = "ok" # note\nn = 8')
        self.assertEqual(errors, [])
        self.assertEqual(
            [(token.lexeme, token.token_type, token.line) for token in tokens],
            [
                ("amount", "Identifier", 1),
                ("=", "Operator", 1),
                ("2.5", "Float", 1),
                ("label", "Identifier", 2),
                ("=", "Operator", 2),
                ('"ok"', "String", 2),
                ("# note", "Comment", 2),
                ("n", "Identifier", 3),
                ("=", "Operator", 3),
                ("8", "Integer", 3),
            ],
        )

    def test_unsupported_character_reports_location_without_stopping(self):
        tokens, errors = tokenize("a = 1\nb = € @ + 2")
        self.assertEqual([token.lexeme for token in tokens][-3:], ["=", "+", "2"])
        self.assertEqual(len(errors), 2)
        self.assertEqual(
            (errors[0].lexeme, errors[0].line, errors[0].column),
            ("€", 2, 5),
        )
        self.assertEqual(
            (errors[1].lexeme, errors[1].line, errors[1].column),
            ("@", 2, 7),
        )

    def test_unterminated_string_is_reported_and_following_line_is_scanned(self):
        tokens, errors = tokenize('text = "unfinished\nnumber = 4')
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].message, "Unterminated string literal")
        self.assertEqual(errors[0].line, 1)
        self.assertIn(("number", 2), [(token.lexeme, token.line) for token in tokens])

    def test_empty_and_whitespace_inputs_are_valid(self):
        self.assertEqual(tokenize(""), ([], []))
        self.assertEqual(tokenize(" \n\t"), ([], []))

    def test_c_style_comments_strings_numbers_and_preprocessor(self):
        from lexer import tokenize

        tokens, errors = tokenize(
            '#include <stdio.h>\n'
            '/* block comment */\n'
            'int main() {\n'
            '    char letter = \'A\';\n'
            '    printf("%d", 0x2A);\n'
            '    // line comment\n'
            '}'
        )
        self.assertEqual(errors, [])
        self.assertIn(("Preprocessor", "#include <stdio.h>"), [
            (token.token_type, token.lexeme) for token in tokens
        ])
        self.assertIn("Character", [token.token_type for token in tokens])
        self.assertIn("0x2A", [token.lexeme for token in tokens])
        self.assertIn("Comment", [token.token_type for token in tokens])

    def test_javascript_and_java_longest_match_operators(self):
        from lexer import tokenize

        tokens, errors = tokenize(
            "const result = value ?? fallback;\n"
            "if (a === b && c !== d) => { return; }"
        )
        self.assertEqual(errors, [])
        lexemes = [token.lexeme for token in tokens]
        self.assertIn("??", lexemes)
        self.assertIn("===", lexemes)
        self.assertIn("!==", lexemes)

    def test_unterminated_block_comment_is_reported(self):
        from lexer import tokenize

        _, errors = tokenize("value = 1\n/* unfinished")
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].message, "Unterminated block comment")
        self.assertEqual(errors[0].line, 2)

    def test_numbers_and_escaped_strings(self):
        tokens, errors = tokenize("value = .25e+2\ntext = 'it\\'s fine'")
        self.assertEqual(errors, [])
        self.assertEqual(
            [(token.lexeme, token.token_type) for token in tokens],
            [
                ("value", "Identifier"),
                ("=", "Operator"),
                (".25e+2", "Float"),
                ("text", "Identifier"),
                ("=", "Operator"),
                (r"'it\'s fine'", "String"),
            ],
        )


if __name__ == "__main__":
    unittest.main()
