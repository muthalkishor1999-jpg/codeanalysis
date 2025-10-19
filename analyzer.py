import ast
import os

def scan_codebase(directory):
    """
    Recursively scans a directory for Python files.
    """
    filepaths = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith(".py"):
                filepaths.append(os.path.join(root, file))
    return filepaths

def get_ast_node(code):
    """
    Generates an AST node from the given code.
    Returns an error string on failure.
    """
    try:
        return ast.parse(code)
    except SyntaxError as e:
        return f"Error parsing code into AST: {e}"

def get_ast(code):
    """
    Generates and returns a string representation of the AST for the given code.
    """
    node = get_ast_node(code)
    if isinstance(node, str):
        return node
    return ast.dump(node)

def process_file(filepath):
    """
    Reads a file and returns its content.
    """
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()