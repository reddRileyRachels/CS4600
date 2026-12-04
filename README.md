# CS4600 MatLang Python Compiler

See Matlang language specifications in [MatlangSpec.pdf](MatlangSpec.pdf)

### Collaborators
- Riley (reddRileyRachels)
- Maria (Maria-bacchetta)
- Braeden (ThatRedBacon)
- Diego (DiegoLobera7)
- Malakai (Pettriemalakai)

## Running The Compiler and Tests

### Compiler

* Demos:    
    - Open terminal from the project directory
    - Run: ``` python main.py demo.mat ```
    - Run: ``` python demo.py ```   
    - Run: ``` python main.py demoComplexExpressionsAndMatrices.mat ``` then ``` python demoComplexExpressionsAndMatrices.py ```

* Write Your Own Matlang: 
    - Create a new file with the extension .mat and write the Matlang program inside 
    - Open terminal from the project directory   
    - Run: ``` python main.py INSERT_PROGRAM_NAME.mat ```    
    - Run: ``` python INSERT_PROGRAM_NAME.py ```   

### Tests
* Open terminal from the project directory
* Run: ``` pip install -r requirements.txt ```   
* Run: ``` pytest ```      

## Contributor Guide

### Branch and File Naming Convention

* Branch   
    - FirstName/TicketNumber/shortened-ticket-title
    - For ticket CS-9(Establish project folder layout and test harness scaffolding) worked on by Riley:  
        - Riley/CS-9/folder-layout-test-scaffolding
    - This will also be what you name your pull request

* File    
    - All lower snake case for python files

### Merging 
* Make a separate branch to develop with **do not** write straight to main (follow the branch naming conventions ^^)
* **Do not merge without making a pull request and managing merge conflicts first**   
* Be sure to pull the current changes into the main branch and merge the changes into your local branch before merging
* Use the discord to notify the team of merging so no versions get overwritten (merge one at a time)  
    - The repo is set up to force you to make a pull request but a code review is not currently required (please let Riley know if this is not working)
* Move tickets in the Kanban according to your progress
* Make meaningful commit messages and name your pull request the **same as your branch**
* Your branch will be deleted once you merge (you will make a new branch for every ticket)


> ## Completed Milestones and Delegation
>  - Project Milestone 1
>     - Define core project interfaces (Token, ASTNode, Symbol, Type). **-Riley and Diego**
>     - Establish project folder layout and test harness scaffolding. **-Riley**
>     - Set up templates and development guidelines. **-Riley**
>  - Project Milestone 2
>     - Lexer Implementations **-Riley**
>     - Lexer Unit Tests **-Riley**
>  - Project Milestone 3
>     - Build AST node hierarchy (Statement, Expression subtypes) **-Braeden**
>     - Implement recursive-descent routines for declarations, assignments, and control flow **-Maria and Diego**
>     - Parser successfully constructs ASTs for basic MatLang program statements **-Maria**
>  - Project Milestone 4
>     - Implement precedence-based expression parsing (parse_additive, parse_multiplicative, etc.) **-Braeden**
>     - Implement 1-token lookahead logic for indexing A[...] vs assignments A = .... **-Riley**
>     - Parser unit tests pass; full AST generation for complex expressions and matrices **-Braeden**
>  - Project Milestone 5
>     - Implement SymbolTable, Scope, and nested lookup logic. **-Diego**
>     - Construct type system primitives (IntType, FloatType, MatrixType(r, c)). **-Diego**
>     - Symbol table validates scope boundaries, variable declarations, and shadowing **-Diego**
>  - Project Milestone 6
>     - Implement semantic checks for matrix dimensions, assignments, and built-ins. **-Maria and Malakai**
>     - Enforce strict typing (no implicit coercions except context-typed integer literals) **-Riley**
>     - Semantic analyzer catches all static type, dimension, and scope errors. **-Maria**
> - Project Milestone 7
>     - Implement CodeGenerator for basic primitives, statements, and indentation control. **-Riley**
>     - Map basic scalar operations, print statements, and control flow to target Python **-Maria**
>     - Implement matrix translation (1-based to 0-based indexing conversion). **-Braeden**
>     - Enforce matrix value semantics using explicit NumPy .copy() calls on assignments. **-Braeden**
>     - AST node generator outputs valid Python code snippets for basic programs. Code generator successfully transforms matrix operations into NumPy code. Working Demo. **-Riley**
