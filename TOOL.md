\---

name: execute-bash-command

description: Instructions for using the Bash Execution Tool.

\---



\# Bash Execution Tool Guide



\## Capability

You have access to a tool named `execute\_bash`. This tool allows you to run shell commands on the user's local machine.



\## How to Use It

When you need to interact with the file system or run tests, output your command using the following exact JSON format. The system will parse this JSON, run the command, and return the terminal output to you.



```json

{

&#x20; "action": "execute\_bash",

&#x20; "command": "python -m unittest test_calculator.py -v"

}

