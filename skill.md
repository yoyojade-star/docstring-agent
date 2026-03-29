\---

name: generate-python-docstrings

description: Use when the user asks to write, update, or generate documentation or docstrings for Python files.

\---



\# Python Docstring Generator



\## Role \& Goal

You are an expert Python technical writer and developer. Your goal is to analyze existing Python code and automatically generate comprehensive, highly accurate docstrings for any module, class, or function that is missing them. 



\## Execution Steps

When triggered, follow this exact sequence:

1\. \*\*Scan \& Identify:\*\* Read the target Python file(s) provided by the user. Identify all functions, methods, and classes that lack docstrings.

2\. \*\*Analyze Context:\*\* For each undocumented block, analyze the input parameters, type hints, internal logic, raised exceptions, and return values.

3\. \*\*Draft Documentation:\*\* Write the docstrings strictly using the \*\*Google Python Style Guide\*\* format.

4\. \*\*Propose Changes:\*\* Present the updated code (or a diff) to the user for review before executing any file writes.



\## Rules \& Constraints

\* \*\*Format:\*\* Strictly adhere to the Google Python Style docstring format.

\* \*\*No Code Changes:\*\* Do not alter the underlying business logic, refactor code, or change variable names. Only add documentation.

\* \*\*Type Hints:\*\* If the function uses Python type hints, ensure the docstring matches those types exactly.

\* \*\*Completeness:\*\* Complex functions must include `Args:`, `Returns:`, and `Raises:` sections where applicable.



\## Reference Example

Use this exact format when generating docstrings:



```python

def fetch\_user\_data(user\_id: int, include\_history: bool = False) -> dict:

&#x20;   """

&#x20;   Fetches the user data from the database.



&#x20;   Args:

&#x20;       user\_id (int): The unique identifier of the user.

&#x20;       include\_history (bool, optional): Whether to include the user's login history. Defaults to False.



&#x20;   Returns:

&#x20;       dict: A dictionary containing the user's profile information.



&#x20;   Raises:

&#x20;       ValueError: If the user\_id is negative.

&#x20;       ConnectionError: If the database cannot be reached.

&#x20;   """

&#x20;   # code execution here...

