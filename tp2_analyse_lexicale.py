# ============================================================
# TP 2 : ANALYSE LEXICALE AVEC LES AUTOMATES FINIS
# Compiler Design
# ============================================================

# ------------------------------------------------------------
# PARTIE 1 : RECONNAISSANCE DES IDENTIFICATEURS
# ------------------------------------------------------------

def is_letter(c):
    """Vérifie si un caractère est une lettre."""
    return c.isalpha()


def is_digit(c):
    """Vérifie si un caractère est un chiffre."""
    return c.isdigit()


def is_identifier(word):
    """
    Un identificateur :
    - commence par une lettre ou _
    - contient ensuite des lettres, chiffres ou _
    """

    if len(word) == 0:
        return False

    # Vérifier le premier caractère
    if not (is_letter(word[0]) or word[0] == '_'):
        return False

    # Vérifier les caractères suivants
    for c in word[1:]:
        if not (is_letter(c) or is_digit(c) or c == '_'):
            return False

    return True


# ------------------------------------------------------------
# PARTIE 2 : RECONNAISSANCE DES NOMBRES
# ------------------------------------------------------------

def recognize_number(number):
    """
    Reconnaît :
    - les entiers : 123
    - les réels : 12.5

    Un réel doit contenir des chiffres avant et après le point.
    """

    if len(number) == 0:
        return False

    state = "q0"

    for c in number:

        if state == "q0":
            if is_digit(c):
                state = "q1"
            else:
                return False

        elif state == "q1":
            if is_digit(c):
                state = "q1"
            elif c == '.':
                state = "q2"
            else:
                return False

        elif state == "q2":
            if is_digit(c):
                state = "q3"
            else:
                return False

        elif state == "q3":
            if is_digit(c):
                state = "q3"
            else:
                return False

    # q1 = entier accepté
    # q3 = réel accepté
    return state == "q1" or state == "q3"


# ------------------------------------------------------------
# PARTIE 3 : ANALYSE LEXICALE AVEC AUTOMATES FINIS
# ------------------------------------------------------------

KEYWORDS = {
    "if", "else", "while", "for",
    "int", "float", "double", "char",
    "return", "void", "class", "public",
    "private", "static", "true", "false"
}

OPERATORS = {
    "+", "-", "*", "/", "%",
    "=", "==", "!=", "<", ">",
    "<=", ">=", "&&", "||", "!"
}

SEPARATORS = {
    ";", ",", "(", ")", "{", "}",
    "[", "]"
}


def lexical_analysis_fa(source_code):

    tokens = []
    errors = []

    i = 0
    line = 1
    column = 1

    while i < len(source_code):

        c = source_code[i]

        # Ignorer les espaces
        if c.isspace():

            if c == '\n':
                line += 1
                column = 1
            else:
                column += 1

            i += 1
            continue

        start_line = line
        start_column = column

        # ----------------------------------------------------
        # RECONNAISSANCE DES IDENTIFICATEURS ET MOTS-CLES
        # ----------------------------------------------------

        if is_letter(c) or c == '_':

            start = i

            while i < len(source_code):
                current = source_code[i]

                if is_letter(current) or is_digit(current) or current == '_':
                    i += 1
                    column += 1
                else:
                    break

            word = source_code[start:i]

            if word in KEYWORDS:
                token_type = "KEYWORD"
            else:
                token_type = "IDENTIFIER"

            tokens.append({
                "type": token_type,
                "value": word,
                "line": start_line,
                "column": start_column
            })

            continue

        # ----------------------------------------------------
        # RECONNAISSANCE DES NOMBRES
        # ----------------------------------------------------

        if is_digit(c):

            start = i

            # Lire les chiffres
            while i < len(source_code) and is_digit(source_code[i]):
                i += 1
                column += 1

            # Vérifier la présence du point décimal
            if i < len(source_code) and source_code[i] == '.':

                i += 1
                column += 1

                # Lire les chiffres après le point
                while i < len(source_code) and is_digit(source_code[i]):
                    i += 1
                    column += 1

            number = source_code[start:i]

            if recognize_number(number):

                if '.' in number:
                    token_type = "REAL"
                else:
                    token_type = "INTEGER"

                tokens.append({
                    "type": token_type,
                    "value": number,
                    "line": start_line,
                    "column": start_column
                })

            else:

                errors.append({
                    "value": number,
                    "line": start_line,
                    "column": start_column,
                    "message": "Invalid number"
                })

            continue

        # ----------------------------------------------------
        # RECONNAISSANCE DES OPERATEURS
        # ----------------------------------------------------

        # Tester d'abord les opérateurs de deux caractères
        two_chars = source_code[i:i + 2]

        if two_chars in OPERATORS:

            tokens.append({
                "type": "OPERATOR",
                "value": two_chars,
                "line": start_line,
                "column": start_column
            })

            i += 2
            column += 2
            continue

        # Tester les opérateurs d'un caractère
        if c in OPERATORS:

            tokens.append({
                "type": "OPERATOR",
                "value": c,
                "line": start_line,
                "column": start_column
            })

            i += 1
            column += 1
            continue

        # ----------------------------------------------------
        # RECONNAISSANCE DES SEPARATEURS
        # ----------------------------------------------------

        if c in SEPARATORS:

            tokens.append({
                "type": "SEPARATOR",
                "value": c,
                "line": start_line,
                "column": start_column
            })

            i += 1
            column += 1
            continue

        # ----------------------------------------------------
        # CARACTERE INVALIDE
        # ----------------------------------------------------

        errors.append({
            "value": c,
            "line": start_line,
            "column": start_column,
            "message": "Invalid character"
        })

        i += 1
        column += 1

    return tokens, errors


# ------------------------------------------------------------
# PARTIE 4 : TESTS DE RECONNAISSANCE
# ------------------------------------------------------------

print("========== TEST IDENTIFICATEURS ==========")

identifiers = [
    "variable",
    "_name",
    "x1",
    "student_2026",
    "123abc",
    "my-name",
    ""
]

for word in identifiers:
    print(word, "=>", is_identifier(word))


print("\n========== TEST NOMBRES ==========")

numbers = [
    "123",
    "45.67",
    "0",
    "12.",
    ".25",
    "12.5.6",
    "abc"
]

for number in numbers:
    print(number, "=>", recognize_number(number))


# ------------------------------------------------------------
# PARTIE 5 : TEST DE L'ANALYSE LEXICALE
# ------------------------------------------------------------

source_code = """
int age = 20;
float moyenne = 15.5;
if (age >= 18) {
    return age + 10;
}
"""

print("\n========== ANALYSE LEXICALE ==========")

tokens, errors = lexical_analysis_fa(source_code)

print("\nTOKENS :")

for token in tokens:
    print(token)

print("\nERRORS :")

if len(errors) == 0:
    print("Aucune erreur lexicale.")

else:
    for error in errors:
        print(error)


# ------------------------------------------------------------
# PARTIE 6 : TEST DES CAS VALIDES ET INVALIDES
# ------------------------------------------------------------

test_cases = [
    "int x = 10;",
    "float price = 12.50;",
    "_student = 2026;",
    "if (x >= 10) return x;",
    "int 2value = 10;",
    "float x = 12.;",
    "x = 10 @ 5;"
]

print("\n========== TEST CASES ==========")

for test in test_cases:

    print("\nSource :", test)

    tokens, errors = lexical_analysis_fa(test)

    print("Tokens :")

    for token in tokens:
        print(token)

    print("Errors :")

    for error in errors:
        print(error)

    if len(errors) == 0:
        print("Résultat : aucune erreur lexicale.")
    else:
        print("Résultat : erreurs lexicales détectées.")