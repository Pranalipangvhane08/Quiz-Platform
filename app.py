from flask import Flask, request, render_template_string, redirect, url_for, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'super_secret_key'

# Database file
DB_NAME = 'pran_quiz.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, emoji TEXT)')
    conn.execute('CREATE TABLE IF NOT EXISTS results (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, subject TEXT, level INTEGER DEFAULT 1, score INTEGER, total INTEGER)')
    columns = [row['name'] for row in conn.execute('PRAGMA table_info(results)').fetchall()]
    if 'level' not in columns:
        conn.execute('ALTER TABLE results ADD COLUMN level INTEGER DEFAULT 1')
    conn.commit()
    conn.close()

init_db()

# --- Quiz data for all subjects ---
QUIZ_DATA = {
    'Java': [
        {'id':1, 'question':'Which of these is not a keyword in Java?', 'options':['1. class','2. interface','3. extends','4. String'], 'answer':'4'},
        {'id':2, 'question':'What is the size of int variable in Java?', 'options':['1. 8 bit','2. 16 bit','3. 32 bit','4. 64 bit'], 'answer':'3'},
        {'id':3, 'question':'Which component is used to compile, debug and execute Java programs?', 'options':['1. JRE','2. JIT','3. JDK','4. JVM'], 'answer':'3'},
        {'id':4, 'question':'What is the extension of compiled java classes?', 'options':['1. .txt','2. .js','3. .class','4. .java'], 'answer':'3'},
        {'id':5, 'question':'Who invented Java Programming?', 'options':['1. Guido van Rossum','2. James Gosling','3. Dennis Ritchie','4. Bjarne Stroustrup'], 'answer':'2'},
        {'id':6, 'question':'Which keyword is used to inherit a class in Java?', 'options':['1. super','2. this','3. extends','4. implements'], 'answer':'3'},
        {'id':7, 'question':'Which class is the superclass of all classes in Java?', 'options':['1. Object','2. String','3. Class','4. System'], 'answer':'1'},
        {'id':8, 'question':'What is the default value of a boolean variable?', 'options':['1. true','2. false','3. null','4. 0'], 'answer':'2'},
        {'id':9, 'question':'Which method is the entry point for any Java program?', 'options':['1. start()','2. run()','3. init()','4. main()'], 'answer':'4'},
        {'id':10, 'question':'Is Java a purely object-oriented programming language?', 'options':['1. Yes','2. No','3. Machine dependent','4. None'], 'answer':'2'},
        {'id':11, 'question':'Which keyword is used to stop method overriding?', 'options':['1. static','2. final','3. constant','4. abstract'], 'answer':'2'},
        {'id':12, 'question':'Strings in Java are...', 'options':['1. Mutable','2. Immutable','3. Primitive Data Types','4. None of these'], 'answer':'2'},
        {'id':13, 'question':'Which collection allows duplicate elements?', 'options':['1. Set','2. Map','3. List','4. HashSet'], 'answer':'3'},
        {'id':14, 'question':'What is used to handle exceptions in Java?', 'options':['1. try-catch','2. if-else','3. switch-case','4. throw-catch'], 'answer':'1'},
        {'id':15, 'question':'Which interface is used to create a thread?', 'options':['1. Thread','2. Runnable','3. Serializable','4. Cloneable'], 'answer':'2'},
        {'id':16, 'question':'Can we overload the main method in Java?', 'options':['1. Yes','2. No','3. Only in abstract classes','4. Only in interfaces'], 'answer':'1'},
        {'id':17, 'question':'What is the package name for standard input/output?', 'options':['1. java.util','2. java.lang','3. java.io','4. java.net'], 'answer':'3'},
        {'id':18, 'question':'What does JVM stand for?', 'options':['1. Java Variable Machine','2. Java Virtual Machine','3. Java Visual Machine','4. None of the above'], 'answer':'2'},
        {'id':19, 'question':'Which of these access specifiers can be used for an interface?', 'options':['1. public','2. protected','3. private','4. All of the above'], 'answer':'1'},
        {'id':20, 'question':'What is the purpose of the "this" keyword?', 'options':['1. Refers to parent class','2. Refers to current object','3. Refers to child class','4. None of these'], 'answer':'2'}
    ],
    'Python': [
        {'id':1, 'question':'What is the extension of Python file?', 'options':['1. .python','2. .pl','3. .py','4. .p'], 'answer':'3'},
        {'id':2, 'question':'Which keyword is used for function in Python language?', 'options':['1. Function','2. def','3. Fun','4. Define'], 'answer':'2'},
        {'id':3, 'question':'Is Python case sensitive?', 'options':['1. Yes','2. No','3. Machine dependent','4. None of the above'], 'answer':'1'},
        {'id':4, 'question':'What will be the output of: print(2 ** 3)?', 'options':['1. 5','2. 6','3. 8','4. 9'], 'answer':'3'},
        {'id':5, 'question':'What is the use of id() function in python?', 'options':['1. Doesn’t have a unique id','2. Returns identity of object','3. All mentioned','4. None mentioned'], 'answer':'2'},
        {'id':6, 'question':'What is the correct way to create a list in Python?', 'options':['1. list = (1, 2, 3)','2. list = [1, 2, 3]','3. list = {1, 2, 3}','4. list = <1, 2, 3>'], 'answer':'2'},
        {'id':7, 'question':'Which symbol is used for single line comment in Python?', 'options':['1. //','2. /*','3. #','4. --'], 'answer':'3'},
        {'id':8, 'question':'What does pip stand for python?', 'options':['1. Pip Installs Python','2. Pip Installs Packages','3. Preferred Installer Program','4. All mentioned'], 'answer':'3'},
        {'id':9, 'question':'What is the maximum length of an identifier in Python?', 'options':['1. 31 characters','2. 63 characters','3. 79 characters','4. No limit'], 'answer':'4'},
        {'id':10, 'question':'Which function is used to get the length of a list?', 'options':['1. length()','2. len()','3. count()','4. size()'], 'answer':'2'},
        {'id':11, 'question':'Which of the following is a mutable data type?', 'options':['1. Tuple','2. String','3. List','4. Number'], 'answer':'3'},
        {'id':12, 'question':'How do you create a dictionary?', 'options':['1. d = []','2. d = ()','3. d = {}','4. d = ""'], 'answer':'3'},
        {'id':13, 'question':'What is the output of print(10 // 3)?', 'options':['1. 3.33','2. 3','3. 4','4. 1'], 'answer':'2'},
        {'id':14, 'question':'Which keyword is used to exit a loop?', 'options':['1. exit','2. break','3. continue','4. return'], 'answer':'2'},
        {'id':15, 'question':'How to define a class in Python?', 'options':['1. class MyClass:','2. def class MyClass:','3. create class MyClass:','4. class MyClass()'], 'answer':'1'},
        {'id':16, 'question':'What is a lambda function?', 'options':['1. Multi-line function','2. Anonymous single-line function','3. Class method','4. None'], 'answer':'2'},
        {'id':17, 'question':'Which statement is used to catch exceptions?', 'options':['1. try-catch','2. try-except','3. do-except','4. catch-error'], 'answer':'2'},
        {'id':18, 'question':'Which of these is a valid boolean value in Python?', 'options':['1. true','2. TRUE','3. True','4. 1'], 'answer':'3'},
        {'id':19, 'question':'How do you convert a string "123" to an integer?', 'options':['1. toInt("123")','2. int("123")','3. parse("123")','4. convert("123")'], 'answer':'2'},
        {'id':20, 'question':'Which of the following represents a tuple?', 'options':['1. [1, 2]','2. {1, 2}','3. (1, 2)','4. <1, 2>'], 'answer':'3'}
    ],
    'WebTech': [
        {'id':1, 'question':'What does HTML stand for?', 'options':['1. Hyper Text Markup Language','2. High Text Markup Language','3. Hyper Tabular Markup Language','4. None'], 'answer':'1'},
        {'id':2, 'question':'What does CSS stand for?', 'options':['1. Creative Style Sheets','2. Cascading Style Sheets','3. Computer Style Sheets','4. Colorful Style Sheets'], 'answer':'2'},
        {'id':3, 'question':'Which HTML tag is used to define an internal style sheet?', 'options':['1. <script>','2. <style>','3. <css>','4. <link>'], 'answer':'2'},
        {'id':4, 'question':'Which HTML tag is used to attach JavaScript?', 'options':['1. <script>','2. <js>','3. <javascript>','4. <code>'], 'answer':'1'},
        {'id':5, 'question':'Which property is used to change the background color?', 'options':['1. color','2. bgcolor','3. background-color','4. bg-color'], 'answer':'3'},
        {'id':6, 'question':'Which HTML tag produces the largest heading?', 'options':['1. <heading>','2. <h6>','3. <h1>','4. <head>'], 'answer':'3'},
        {'id':7, 'question':'Which tag is used to create a line break in HTML?', 'options':['1. <break>','2. <lb>','3. <br>','4. <newline>'], 'answer':'3'},
        {'id':8, 'question':'How do you create an ordered list?', 'options':['1. <ul>','2. <ol>','3. <li>','4. <list>'], 'answer':'2'},
        {'id':9, 'question':'What is the correct CSS syntax?', 'options':['1. body {color: black;}','2. {body;color:black;}','3. body:color=black;','4. {body:color=black;}'], 'answer':'1'},
        {'id':10, 'question':'How do you select an element with id "demo" in CSS?', 'options':['1. .demo','2. #demo','3. demo','4. *demo'], 'answer':'2'},
        {'id':11, 'question':'How do you select elements with class name "test"?', 'options':['1. #test','2. *test','3. .test','4. test'], 'answer':'3'},
        {'id':12, 'question':'Which CSS property controls text size?', 'options':['1. text-style','2. text-size','3. font-size','4. font-style'], 'answer':'3'},
        {'id':13, 'question':'Inside which HTML element do we put the JavaScript?', 'options':['1. <javascript>','2. <scripting>','3. <js>','4. <script>'], 'answer':'4'},
        {'id':14, 'question':'How do you write "Hello World" in an alert box?', 'options':['1. alertBox("Hello World");','2. msg("Hello World");','3. alert("Hello World");','4. msgBox("Hello World");'], 'answer':'3'},
        {'id':15, 'question':'How do you create a function in JavaScript?', 'options':['1. function = myFunction()','2. function myFunction()','3. function:myFunction()','4. create myFunction()'], 'answer':'2'},
        {'id':16, 'question':'Which operator is used to assign a value to a variable?', 'options':['1. *','2. -','3. =','4. x'], 'answer':'3'},
        {'id':17, 'question':'Which event occurs when the user clicks on an HTML element?', 'options':['1. onmouseover','2. onchange','3. onclick','4. onmouseclick'], 'answer':'3'},
        {'id':18, 'question':'How can you make a numbered list?', 'options':['1. <list>','2. <ul>','3. <ol>','4. <dl>'], 'answer':'3'},
        {'id':19, 'question':'What is the default value of the position property in CSS?', 'options':['1. relative','2. fixed','3. absolute','4. static'], 'answer':'4'},
        {'id':20, 'question':'Which CSS property is used to make text bold?', 'options':['1. font-weight: bold;','2. style: bold;','3. font: bold;','4. text-decoration: bold;'], 'answer':'1'}
    ],
    'CPP': [
        {'id':1, 'question':'Who invented C++?', 'options':['1. Dennis Ritchie','2. Bjarne Stroustrup','3. James Gosling','4. Guido van Rossum'], 'answer':'2'},
        {'id':2, 'question':'What is the extension of C++ files?', 'options':['1. .c','2. .cp','3. .cpp','4. .cplus'], 'answer':'3'},
        {'id':3, 'question':'Which object is used for standard input in C++?', 'options':['1. cin','2. cout','3. input','4. scan'], 'answer':'1'},
        {'id':4, 'question':'Which object is used for standard output in C++?', 'options':['1. cin','2. cout','3. print','4. echo'], 'answer':'2'},
        {'id':5, 'question':'Which OOP principle hides the internal details of an object?', 'options':['1. Inheritance','2. Polymorphism','3. Abstraction','4. Encapsulation'], 'answer':'4'},
        {'id':6, 'question':'What is the default access specifier in a C++ class?', 'options':['1. private','2. public','3. protected','4. default'], 'answer':'1'},
        {'id':7, 'question':'Which operator is used to access members of a class through a pointer?', 'options':['1. .','2. ->','3. *','4. &'], 'answer':'2'},
        {'id':8, 'question':'Which operator is used for dynamic memory allocation?', 'options':['1. alloc','2. malloc','3. new','4. create'], 'answer':'3'},
        {'id':9, 'question':'Which operator is used for dynamic memory deallocation?', 'options':['1. delete','2. free','3. remove','4. destroy'], 'answer':'1'},
        {'id':10, 'question':'Can we overload a constructor in C++?', 'options':['1. Yes','2. No','3. Only in derived class','4. Machine dependent'], 'answer':'1'},
        {'id':11, 'question':'Can we overload a destructor in C++?', 'options':['1. Yes','2. No','3. Only in base class','4. Sometimes'], 'answer':'2'},
        {'id':12, 'question':'What is the size of char data type in C++?', 'options':['1. 1 byte','2. 2 bytes','3. 4 bytes','4. 8 bytes'], 'answer':'1'},
        {'id':13, 'question':'Which symbol is used for inheritance in C++?', 'options':['1. ::','2. ->','3. :','4. .'], 'answer':'3'},
        {'id':14, 'question':'Which of the following is NOT a loop structure in C++?', 'options':['1. for','2. while','3. do-while','4. repeat-until'], 'answer':'4'},
        {'id':15, 'question':'Which operator is known as the address-of operator?', 'options':['1. *','2. &','3. %','4. $'], 'answer':'2'},
        {'id':16, 'question':'Which operator is known as the dereference operator?', 'options':['1. *','2. &','3. ->','4. .'], 'answer':'1'},
        {'id':17, 'question':'Which library is used for string handling in C++?', 'options':['1. <iostream>','2. <math>','3. <string>','4. <stdlib>'], 'answer':'3'},
        {'id':18, 'question':'What is a friend function in C++?', 'options':['1. Can access private members','2. Cannot access private members','3. Is a member of the class','4. None'], 'answer':'1'},
        {'id':19, 'question':'Which block is used to catch exceptions in C++?', 'options':['1. try','2. catch','3. throw','4. finally'], 'answer':'2'},
        {'id':20, 'question':'What is the standard return type of the main() function in C++?', 'options':['1. int','2. void','3. float','4. double'], 'answer':'1'}
    ],
    'SQL': [
        {'id':1, 'question':'What does SQL stand for?', 'options':['1. Structured Query Language','2. Strong Question Language','3. Structured Question Language','4. None'], 'answer':'1'},
        {'id':2, 'question':'Which statement is used to extract data from a database?', 'options':['1. GET','2. SELECT','3. OPEN','4. EXTRACT'], 'answer':'2'},
        {'id':3, 'question':'Which statement is used to update data in a database?', 'options':['1. SAVE AS','2. MODIFY','3. UPDATE','4. ALTER'], 'answer':'3'},
        {'id':4, 'question':'Which statement is used to delete data from a database?', 'options':['1. DELETE','2. REMOVE','3. DROP','4. COLLAPSE'], 'answer':'1'},
        {'id':5, 'question':'Which statement is used to insert new data in a database?', 'options':['1. ADD NEW','2. INSERT NEW','3. ADD RECORD','4. INSERT INTO'], 'answer':'4'},
        {'id':6, 'question':'Which clause is used to filter records?', 'options':['1. WHERE','2. FILTER','3. HAVING','4. ORDER BY'], 'answer':'1'},
        {'id':7, 'question':'Which keyword is used to sort the result-set?', 'options':['1. SORT BY','2. ORDER BY','3. ALIGN BY','4. GROUP BY'], 'answer':'2'},
        {'id':8, 'question':'Which statement is used to return only different values?', 'options':['1. SELECT DIFFERENT','2. SELECT UNIQUE','3. SELECT DISTINCT','4. SELECT ALL'], 'answer':'3'},
        {'id':9, 'question':'Which operator is used to search for a specified pattern in a column?', 'options':['1. GET','2. LIKE','3. MATCH','4. SEARCH'], 'answer':'2'},
        {'id':10, 'question':'Which keyword is used to sort the result-set in descending order?', 'options':['1. DOWN','2. DESC','3. SORT DOWN','4. DESCENDING'], 'answer':'2'},
        {'id':11, 'question':'Which SQL function is used to count the number of rows?', 'options':['1. NUM()','2. TOTAL()','3. COUNT()','4. SUM()'], 'answer':'3'},
        {'id':12, 'question':'Which function returns the highest value?', 'options':['1. MAX()','2. TOP()','3. HIGHEST()','4. UPPER()'], 'answer':'1'},
        {'id':13, 'question':'Which clause groups rows that have the same values?', 'options':['1. ORDER BY','2. SORT BY','3. MATCH BY','4. GROUP BY'], 'answer':'4'},
        {'id':14, 'question':'What is a Primary Key?', 'options':['1. Unique & Not Null','2. Allows duplicates','3. Allows Nulls','4. Links tables'], 'answer':'1'},
        {'id':15, 'question':'What is a Foreign Key?', 'options':['1. Unique key in table','2. A key linking two tables','3. Auto-incremented key','4. Not null key'], 'answer':'2'},
        {'id':16, 'question':'Which JOIN returns all rows from the left table, and matched rows from right?', 'options':['1. INNER JOIN','2. RIGHT JOIN','3. LEFT JOIN','4. FULL JOIN'], 'answer':'3'},
        {'id':17, 'question':'Which statement is used to create a database table?', 'options':['1. CREATE TABLE','2. MAKE TABLE','3. NEW TABLE','4. ADD TABLE'], 'answer':'1'},
        {'id':18, 'question':'Which statement is used to delete a table entirely?', 'options':['1. DELETE TABLE','2. DROP TABLE','3. REMOVE TABLE','4. TRUNCATE TABLE'], 'answer':'2'},
        {'id':19, 'question':'Which statement adds a new column to an existing table?', 'options':['1. MODIFY TABLE','2. UPDATE TABLE','3. ALTER TABLE','4. CHANGE TABLE'], 'answer':'3'},
        {'id':20, 'question':'Which statement deletes all rows without deleting the table structure?', 'options':['1. DROP','2. DELETE','3. REMOVE','4. TRUNCATE'], 'answer':'4'}
    ],
    'DSA': [
        {'id':1, 'question':'Which data structure uses LIFO?', 'options':['1. Queue','2. Stack','3. Tree','4. Graph'], 'answer':'2'},
        {'id':2, 'question':'Which data structure uses FIFO?', 'options':['1. Queue','2. Stack','3. Tree','4. Graph'], 'answer':'1'},
        {'id':3, 'question':'What is the time complexity of binary search?', 'options':['1. O(n)','2. O(n log n)','3. O(log n)','4. O(1)'], 'answer':'3'},
        {'id':4, 'question':'Which sorting algorithm is the fastest in average case?', 'options':['1. Bubble Sort','2. Quick Sort','3. Selection Sort','4. Insertion Sort'], 'answer':'2'},
        {'id':5, 'question':'What is a node with no children called in a tree?', 'options':['1. Root','2. Leaf','3. Edge','4. Branch'], 'answer':'2'},
        {'id':6, 'question':'Which data structure is used for BFS in a graph?', 'options':['1. Stack','2. Queue','3. Array','4. Linked List'], 'answer':'2'},
        {'id':7, 'question':'Which data structure is used for DFS in a graph?', 'options':['1. Queue','2. Stack','3. Array','4. Tree'], 'answer':'2'},
        {'id':8, 'question':'What is the worst-case time complexity of Quick Sort?', 'options':['1. O(n)','2. O(n log n)','3. O(n^2)','4. O(log n)'], 'answer':'3'},
        {'id':9, 'question':'Which of the following is a non-linear data structure?', 'options':['1. Array','2. Linked List','3. Stack','4. Tree'], 'answer':'4'},
        {'id':10, 'question':'In a linked list, each node contains data and a...', 'options':['1. Pointer to next node','2. Array index','3. Value','4. Counter'], 'answer':'1'},
        {'id':11, 'question':'A binary tree can have a maximum of how many children per node?', 'options':['1. 1','2. 2','3. 3','4. Unlimited'], 'answer':'2'},
        {'id':12, 'question':'What is the operation of inserting an element into a stack called?', 'options':['1. Pop','2. Push','3. Insert','4. Append'], 'answer':'2'},
        {'id':13, 'question':'What is the operation of removing an element from a stack called?', 'options':['1. Pop','2. Push','3. Delete','4. Remove'], 'answer':'1'},
        {'id':14, 'question':'Which traversal visits the root node first?', 'options':['1. Inorder','2. Preorder','3. Postorder','4. Level-order'], 'answer':'2'},
        {'id':15, 'question':'What does a hash table use to map keys to values?', 'options':['1. Hash function','2. Binary search','3. Linear search','4. Tree traversal'], 'answer':'1'},
        {'id':16, 'question':'Which graph representation uses a 2D array?', 'options':['1. Adjacency List','2. Adjacency Matrix','3. Edge List','4. Node List'], 'answer':'2'},
        {'id':17, 'question':'What is a full binary tree?', 'options':['1. Every node has 0 or 2 children','2. All leaves are at same level','3. Only root exists','4. Unbalanced tree'], 'answer':'1'},
        {'id':18, 'question':'Minimum number of edges in a connected graph with N vertices?', 'options':['1. N','2. N-1','3. N/2','4. N^2'], 'answer':'2'},
        {'id':19, 'question':'Which structure allows insertion/deletion at both ends?', 'options':['1. Queue','2. Stack','3. Deque','4. Array'], 'answer':'3'},
        {'id':20, 'question':'What is the time complexity of inserting at the head of a linked list?', 'options':['1. O(n)','2. O(1)','3. O(log n)','4. O(n^2)'], 'answer':'2'}
    ],
    'OS': [
        {'id':1, 'question':'What is the core of an Operating System called?', 'options':['1. Shell','2. Kernel','3. GUI','4. Command Prompt'], 'answer':'2'},
        {'id':2, 'question':'Which OS algorithm is used for deadlock avoidance?', 'options':['1. Round Robin','2. FCFS','3. Banker’s Algorithm','4. Elevator Algorithm'], 'answer':'3'},
        {'id':3, 'question':'What is a process?', 'options':['1. Program in memory','2. Program in execution','3. A file','4. A thread'], 'answer':'2'},
        {'id':4, 'question':'What is the main function of the command interpreter?', 'options':['1. Get and execute user specified command','2. Memory management','3. Process scheduling','4. IO management'], 'answer':'1'},
        {'id':5, 'question':'In OS, what does PCB stand for?', 'options':['1. Printed Circuit Board','2. Process Control Block','3. Program Counter Block','4. Primary Control Block'], 'answer':'2'},
        {'id':6, 'question':'Which scheduling algorithm allocates the CPU first to the process that requests first?', 'options':['1. SJF','2. Priority Scheduling','3. FCFS','4. Round Robin'], 'answer':'3'},
        {'id':7, 'question':'What is virtual memory?', 'options':['1. Cache memory','2. Physical memory','3. Illusion of large main memory','4. Flash memory'], 'answer':'3'},
        {'id':8, 'question':'What causes thrashing?', 'options':['1. Too many threads','2. High CPU utilization','3. Frequent page faults','4. Deadlock'], 'answer':'3'},
        {'id':9, 'question':'Which of these is a synchronization tool?', 'options':['1. Thread','2. Semaphore','3. Pipe','4. Socket'], 'answer':'2'},
        {'id':10, 'question':'What is a thread?', 'options':['1. Heavyweight process','2. Lightweight process','3. OS interrupt','4. Hardware part'], 'answer':'2'},
        {'id':11, 'question':'Which of the following is not an OS?', 'options':['1. Windows','2. Linux','3. Oracle','4. macOS'], 'answer':'3'},
        {'id':12, 'question':'What is the initial program that runs when a computer boots up?', 'options':['1. Kernel','2. Bootstrap program','3. GUI','4. Compiler'], 'answer':'2'},
        {'id':13, 'question':'Deadlock requires which of the following conditions?', 'options':['1. Mutual exclusion','2. Hold and wait','3. No preemption','4. All of the above'], 'answer':'4'},
        {'id':14, 'question':'What is context switching?', 'options':['1. Switching CPU to another process','2. Changing memory limits','3. Turning off computer','4. None'], 'answer':'1'},
        {'id':15, 'question':'Which memory allocation technique suffers from external fragmentation?', 'options':['1. Paging','2. Segmentation','3. Continuous allocation','4. Both 2 and 3'], 'answer':'4'},
        {'id':16, 'question':'What is the time quantum used in?', 'options':['1. FCFS','2. SJF','3. Round Robin','4. Priority Scheduling'], 'answer':'3'},
        {'id':17, 'question':'Which is the fastest memory in a computer system?', 'options':['1. Main memory','2. Cache','3. Registers','4. Hard Disk'], 'answer':'3'},
        {'id':18, 'question':'An interrupt can be generated by...', 'options':['1. Hardware','2. Software','3. Both 1 and 2','4. Neither'], 'answer':'3'},
        {'id':19, 'question':'What does LRU stand for in page replacement?', 'options':['1. Last Recently Used','2. Least Recently Used','3. Lowest Rate Used','4. None'], 'answer':'2'},
        {'id':20, 'question':'A file is a collection of related...', 'options':['1. Information/Data','2. Hardware','3. OS','4. Processes'], 'answer':'1'}
    ],
    'CN': [
        {'id':1, 'question':'How many layers are in the OSI model?', 'options':['1. 4','2. 5','3. 6','4. 7'], 'answer':'4'},
        {'id':2, 'question':'Which layer is responsible for routing?', 'options':['1. Data Link','2. Network','3. Transport','4. Physical'], 'answer':'2'},
        {'id':3, 'question':'What does TCP stand for?', 'options':['1. Transmission Control Protocol','2. Transfer Control Protocol','3. Transmission Com Protocol','4. Transfer Com Protocol'], 'answer':'1'},
        {'id':4, 'question':'Which protocol is used for secure web browsing?', 'options':['1. HTTP','2. FTP','3. HTTPS','4. SMTP'], 'answer':'3'},
        {'id':5, 'question':'Which device operates at the Data Link layer?', 'options':['1. Router','2. Switch','3. Hub','4. Repeater'], 'answer':'2'},
        {'id':6, 'question':'What is the size of an IPv4 address?', 'options':['1. 16 bits','2. 32 bits','3. 64 bits','4. 128 bits'], 'answer':'2'},
        {'id':7, 'question':'What is the size of an IPv6 address?', 'options':['1. 32 bits','2. 64 bits','3. 128 bits','4. 256 bits'], 'answer':'3'},
        {'id':8, 'question':'Which protocol is used to send emails?', 'options':['1. IMAP','2. POP3','3. SMTP','4. FTP'], 'answer':'3'},
        {'id':9, 'question':'Which network topology requires a central controller or hub?', 'options':['1. Star','2. Mesh','3. Ring','4. Bus'], 'answer':'1'},
        {'id':10, 'question':'What does MAC stand for in MAC address?', 'options':['1. Media Access Control','2. Memory Access Control','3. Media Address Control','4. Main Access Control'], 'answer':'1'},
        {'id':11, 'question':'Which port does HTTP use by default?', 'options':['1. 21','2. 25','3. 80','4. 443'], 'answer':'3'},
        {'id':12, 'question':'What converts domain names to IP addresses?', 'options':['1. DHCP','2. DNS','3. ARP','4. RARP'], 'answer':'2'},
        {'id':13, 'question':'Which layer provides end-to-end reliability?', 'options':['1. Network','2. Transport','3. Session','4. Presentation'], 'answer':'2'},
        {'id':14, 'question':'What does LAN stand for?', 'options':['1. Local Area Network','2. Large Area Network','3. Long Area Network','4. Logical Area Network'], 'answer':'1'},
        {'id':15, 'question':'Which is a connectionless protocol?', 'options':['1. TCP','2. UDP','3. FTP','4. SSH'], 'answer':'2'},
        {'id':16, 'question':'What is the broadcast MAC address?', 'options':['1. 00:00:00:00:00:00','2. FF:FF:FF:FF:FF:FF','3. 255.255.255.255','4. None'], 'answer':'2'},
        {'id':17, 'question':'Which protocol dynamically assigns IP addresses?', 'options':['1. DNS','2. DHCP','3. ICMP','4. SMTP'], 'answer':'2'},
        {'id':18, 'question':'The ping command uses which protocol?', 'options':['1. TCP','2. UDP','3. ICMP','4. IGMP'], 'answer':'3'},
        {'id':19, 'question':'Which cable type uses light to transmit data?', 'options':['1. Coaxial','2. Twisted pair','3. Fiber optic','4. Copper'], 'answer':'3'},
        {'id':20, 'question':'What does WAN stand for?', 'options':['1. Wide Area Network','2. World Area Network','3. Web Area Network','4. Wireless Area Network'], 'answer':'1'}
    ]
}

# --- Colorful and vibrant CSS theme ---

# --- Level system ---
LEVEL_COUNT = 10
QUESTIONS_PER_LEVEL = 5

def get_level_questions(subject, level):
    if subject not in QUIZ_DATA or not 1 <= level <= LEVEL_COUNT:
        return []
    start = (level - 1) * QUESTIONS_PER_LEVEL
    result = []
    for index, q in enumerate(QUIZ_DATA[subject][start:start + QUESTIONS_PER_LEVEL], 1):
        item = dict(q)
        item['id'] = index
        result.append(item)
    return result

def level_name(level):
    return {1:'Beginner',2:'Easy',3:'Easy +',4:'Intermediate',5:'Intermediate +',6:'Advanced',7:'Hard',8:'Hard +',9:'Expert',10:'Master'}.get(level,'Level')

def stars_for_percentage(percentage):
    if percentage >= 90: return 3
    if percentage >= 60: return 2
    if percentage >= 40: return 1
    return 0

def completed_levels(username, subject):
    conn = get_db_connection()
    rows = conn.execute('SELECT level, score, total FROM results WHERE username = ? AND subject = ? ORDER BY level ASC, id DESC',(username,subject)).fetchall()
    conn.close()
    completed = {}
    for row in rows:
        if row['level'] not in completed:
            pct = int((row['score'] / row['total']) * 100) if row['total'] else 0
            completed[row['level']] = {'score':row['score'],'total':row['total'],'percentage':pct,'stars':stars_for_percentage(pct)}
    return completed

def is_level_unlocked(username, subject, level):
    return level == 1 or (level - 1) in completed_levels(username, subject)

def subject_display(subject):
    return {'CPP':'C++','CN':'Computer Networks','WebTech':'WEBTECH'}.get(subject, subject)

BASE_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
    
    * { margin: 0; padding: 0; box-sizing: border-box; font-family: 'Poppins', sans-serif; }
    
    body { 
        background: linear-gradient(-45deg, #FF9A9E, #FECFEF, #A1C4FD, #C2E9FB);
        background-size: 400% 400%;
        animation: gradientBG 12s ease infinite;
        min-height: 100vh; 
        color: #2d3436;
        display: flex; align-items: center; justify-content: center; padding: 20px;
    }
    
    @keyframes gradientBG {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* Floating Animation for New Logo */
    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-15px); }
        100% { transform: translateY(0px); }
    }
    
    .container { 
        background: #ffffff; 
        padding: 40px; 
        border-radius: 24px; 
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.1); 
        width: 100%; 
        animation: scaleUp 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards;
    }
    
    @keyframes scaleUp {
        from { opacity: 0; transform: scale(0.9); }
        to { opacity: 1; transform: scale(1); }
    }

    h1, h2, h3, h4 { color: #2d3436; font-weight: 700; }
    
    input[type="text"] { 
        width: 100%; padding: 15px 20px; margin: 20px 0; 
        background: #f8f9fa; color: #333;
        border: 2px solid #e9ecef; 
        border-radius: 12px; font-size: 16px; 
        transition: all 0.3s ease; 
    }
    input[type="text"]:focus { 
        border-color: #6c5ce7; background: #fff; outline: none; 
        box-shadow: 0 0 15px rgba(108, 92, 231, 0.15);
    }
    
    .btn { 
        display: inline-block; 
        background: linear-gradient(135deg, #6c5ce7 0%, #a29bfe 100%);
        color: #fff; text-align: center; 
        padding: 14px 28px; border: none; border-radius: 12px; 
        text-decoration: none; font-size: 16px; font-weight: 600; 
        cursor: pointer; transition: all 0.3s ease; width: 100%;
        box-shadow: 0 8px 20px rgba(108, 92, 231, 0.3);
    }
    .btn:hover { 
        transform: translateY(-4px); 
        box-shadow: 0 12px 25px rgba(108, 92, 231, 0.5); 
    }
    
    .btn-pink { 
        background: linear-gradient(135deg, #fd79a8 0%, #e84393 100%);
        box-shadow: 0 8px 20px rgba(232, 67, 147, 0.3);
    }
    .btn-pink:hover { box-shadow: 0 12px 25px rgba(232, 67, 147, 0.5); }

    ::-webkit-scrollbar { width: 8px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: #b2bec3; border-radius: 10px; }
    ::-webkit-scrollbar-thumb:hover { background: #6c5ce7; }
</style>
"""

LOGIN_HTML = """
<!DOCTYPE html><html><head><title>Login - Pran Quiz</title>""" + BASE_CSS + """
</head><body>
    <div class="container" style="max-width: 450px; text-align: center;">
        <!-- NEW FANTASTIC 3D FLOATING LOGO -->
        <img src="https://cdn-icons-png.flaticon.com/512/3413/3413535.png" width="120" style="margin-bottom: 20px; filter: drop-shadow(0 15px 20px rgba(0,0,0,0.15)); animation: float 3s ease-in-out infinite;">
        
        <h1 style="background: linear-gradient(135deg, #6c5ce7 0%, #fd79a8 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 36px; font-weight: 800;">Pran Quiz</h1>
        <p style="margin-top: 10px; color: #636e72; font-size: 16px; font-weight: 500;">Enter your full name to start learning!</p>
        <form method="POST">
            <input type="text" name="username" placeholder="E.g. Pranali..." required autocomplete="off">
            <button type="submit" class="btn btn-pink" style="font-size: 18px;">Let's Go! 🚀</button>
        </form>
    </div>
</body></html>
"""

DASHBOARD_HTML = """
<!DOCTYPE html><html><head><title>Dashboard - Pran Quiz</title>""" + BASE_CSS + """
<style>
.header-panel{display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #f1f2f6;padding-bottom:20px;margin-bottom:25px;gap:20px}.emoji-box{background:#f8f9fa;padding:20px;border-radius:16px;margin-bottom:30px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:15px;box-shadow:inset 0 2px 10px rgba(0,0,0,.02)}.emoji-option{font-size:26px;cursor:pointer;padding:8px;border-radius:12px;transition:.3s;border:2px solid transparent;background:#fff;box-shadow:0 4px 10px rgba(0,0,0,.05)}.emoji-option:hover{transform:scale(1.1)}input[type=radio]:checked+.emoji-option{border-color:#6c5ce7;background:#e0e7ff;transform:scale(1.1)}input[type=radio]{display:none}.subject-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:20px}.sub-card{background:#fff;padding:25px 15px;border-radius:20px;text-align:center;transition:.3s;border:1px solid #f1f2f6;box-shadow:0 10px 25px rgba(0,0,0,.04)}.sub-img{width:65px;height:65px;margin-bottom:15px;transition:.3s}.sub-card h4{margin-bottom:15px;color:#2d3436;letter-spacing:.5px;font-weight:700}.sub-card:hover{transform:translateY(-10px);border-color:#a29bfe;box-shadow:0 15px 35px rgba(108,92,231,.15)}.sub-card:hover .sub-img{transform:scale(1.1)}
</style></head><body style="padding-top:50px;padding-bottom:50px;align-items:flex-start"><div class="container" style="max-width:1050px">
<div class="header-panel"><h2 style="font-size:28px;background:linear-gradient(135deg,#6c5ce7 0%,#fd79a8 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent">Pran Quiz</h2><h3 style="color:#6c5ce7;font-size:24px">{{ user_emoji }} Hi, {{ user }}!</h3></div>
<div style="text-align:center;margin-bottom:15px"><a href="/leaderboard" class="btn" style="width:auto;background:#6c5ce7;margin-right:8px">🏆 Leaderboard</a><a href="/profile" class="btn" style="width:auto;background:#00cec9">👤 Edit Profile</a></div>
<div style="margin-bottom:40px;text-align:center"><a href="/leaderboard" class="btn btn-pink" style="font-size:18px;padding:16px 30px;border-radius:50px;max-width:400px;font-weight:700">🏆 Check Global Leaderboard</a></div>
<h3 style="margin-bottom:20px;color:#636e72;font-size:20px">Choose a subject and continue your levels:</h3>
<div class="subject-grid">
<div class="sub-card"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/java/java-original.svg" class="sub-img"><h4>JAVA</h4><a href="/levels/Java" class="btn">View Levels</a></div>
<div class="sub-card"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" class="sub-img"><h4>PYTHON</h4><a href="/levels/Python" class="btn">View Levels</a></div>
<div class="sub-card"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/html5/html5-original.svg" class="sub-img"><h4>WEBTECH</h4><a href="/levels/WebTech" class="btn">View Levels</a></div>
<div class="sub-card"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/cplusplus/cplusplus-original.svg" class="sub-img"><h4>C++</h4><a href="/levels/CPP" class="btn">View Levels</a></div>
<div class="sub-card"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/mysql/mysql-original.svg" class="sub-img"><h4>SQL</h4><a href="/levels/SQL" class="btn">View Levels</a></div>
<div class="sub-card"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/neo4j/neo4j-original.svg" class="sub-img"><h4>DSA</h4><a href="/levels/DSA" class="btn">View Levels</a></div>
<div class="sub-card"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/linux/linux-original.svg" class="sub-img"><h4>OS</h4><a href="/levels/OS" class="btn">View Levels</a></div>
<div class="sub-card"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/networkx/networkx-original.svg" class="sub-img"><h4>NETWORKS</h4><a href="/levels/CN" class="btn">View Levels</a></div>
</div><div style="text-align:center;margin-top:40px"><a href="/logout" style="color:#d63031;text-decoration:none;font-weight:600;font-size:16px">Logout</a></div>
</div></body></html>
"""


PROFILE_HTML = """
<!DOCTYPE html><html><head><title>Profile - Pran Quiz</title>""" + BASE_CSS + """
<style>.profile-card{text-align:center;max-width:600px;margin:auto}.avatar-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:15px;margin:25px 0}.avatar-option{font-size:38px;padding:18px;background:#f8f9fa;border:3px solid transparent;border-radius:18px;cursor:pointer;transition:.25s}.avatar-option:hover{transform:scale(1.06);border-color:#a29bfe}.avatar-radio{display:none}.avatar-radio:checked+.avatar-option{border-color:#6c5ce7;background:#e0e7ff;transform:scale(1.06)}</style>
</head><body><div class="container profile-card"><h1 style="color:#6c5ce7">👤 Edit Profile</h1><p style="color:#636e72;margin-top:8px">Update your Pran Quiz avatar</p><div style="font-size:80px;margin:25px 0">{{ user_emoji }}</div><form method="POST" action="/update_emoji"><div class="avatar-grid">{% for e in emojis %}<label><input class="avatar-radio" type="radio" name="new_emoji" value="{{ e }}" {% if e==user_emoji %}checked{% endif %}><div class="avatar-option">{{ e }}</div></label>{% endfor %}</div><button type="submit" class="btn btn-pink">Save Profile</button></form><a href="/dashboard" class="btn" style="margin-top:15px;background:#b2bec3;color:#2d3436;box-shadow:none">← Back to Dashboard</a></div></body></html>
"""


LEADERBOARD_HTML = """
<!DOCTYPE html><html><head><title>Leaderboard - Pran Quiz</title>""" + BASE_CSS + """
<style>table{width:100%;border-collapse:collapse;margin-top:20px;background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 10px 30px rgba(0,0,0,.05)}th,td{padding:16px;text-align:left;border-bottom:1px solid #f1f2f6}th{background:linear-gradient(135deg,#6c5ce7,#a29bfe);color:#fff}tr:nth-child(even){background:#f8f9fa}.star{color:#f1c40f;letter-spacing:2px}</style>
</head><body style="align-items:flex-start;padding-top:50px"><div class="container" style="max-width:950px"><h1 style="text-align:center;background:linear-gradient(135deg,#fd79a8,#e84393);-webkit-background-clip:text;-webkit-text-fill-color:transparent">🏆 Top Scorers</h1><p style="text-align:center;color:#636e72">See who is leading the Pran Quiz levels!</p><div style="max-height:520px;overflow-y:auto"><table><tr><th>Player</th><th>Subject</th><th>Level</th><th>Score</th><th>Percentage</th><th>Review</th></tr>{% for row in data %}<tr><td style="font-weight:700"><span style="font-size:24px;margin-right:10px">{{ row['emoji'] }}</span>{{ row['username'] }}</td><td>{{ subject_display(row['subject']) }}</td><td><b>Level {{ row['level'] }}</b></td><td><b style="color:#6c5ce7">{{ row['score'] }}</b> / {{ row['total'] }}</td><td>{{ row['percentage'] }}%</td><td class="star">{{ '★'*row['stars'] }}{{ '☆'*(3-row['stars']) }}</td></tr>{% endfor %}</table></div><div style="text-align:center;margin-top:40px"><a href="/dashboard" class="btn" style="width:auto;background:#b2bec3;color:#2d3436;box-shadow:none">← Return to Dashboard</a></div></div></body></html>
"""


LEVELS_HTML = """
<!DOCTYPE html><html><head><title>{{ subject_display(subject) }} Levels - Pran Quiz</title>""" + BASE_CSS + """<style>.level-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:18px;margin-top:25px}.level-card{background:#fff;border:1px solid #f1f2f6;border-radius:20px;padding:22px;text-align:center;box-shadow:0 10px 25px rgba(0,0,0,.05)}.locked{opacity:.55}.done{border:2px solid #00b894}.level-num{font-size:28px;font-weight:800;color:#6c5ce7}.star{color:#f1c40f;font-size:21px;letter-spacing:2px}</style></head><body style="align-items:flex-start;padding-top:50px"><div class="container" style="max-width:1050px"><div style="display:flex;justify-content:space-between;align-items:center"><div><h2 style="color:#6c5ce7">{{ subject_display(subject) }}</h2><p style="color:#636e72">10 levels • 5 questions per level</p></div><a href="/dashboard" class="btn" style="width:auto">← Dashboard</a></div><div class="level-grid">{% for level in range(1,11) %}{% set info=completed.get(level) %}{% set unlocked=(level==1) or (level-1 in completed) %}<div class="level-card {% if not unlocked %}locked{% endif %} {% if info %}done{% endif %}"><div class="level-num">Level {{ level }}</div><div style="font-weight:700;color:#636e72">{{ level_name(level) }}</div>{% if info %}<div style="color:#00b894;font-weight:700">Completed</div><div>{{ info.score }}/{{ info.total }} • {{ info.percentage }}%</div><div class="star">{{ '★'*info.stars }}{{ '☆'*(3-info.stars) }}</div><a href="/quiz/{{ subject }}/{{ level }}" class="btn" style="margin-top:10px">Replay Level</a>{% elif unlocked %}<div style="color:#00b894;font-weight:700;margin:10px">Unlocked</div><div style="color:#636e72">5 Questions</div><a href="/quiz/{{ subject }}/{{ level }}" class="btn" style="margin-top:10px">Start Level</a>{% else %}<div style="font-size:28px;margin:10px">🔒</div><div style="color:#636e72;font-size:13px">Complete Level {{ level-1 }} first</div>{% endif %}</div>{% endfor %}</div></div></body></html>
"""

QUIZ_HTML = """
<!DOCTYPE html><html><head><title>{{ subject_display(subject) }} - Level {{ level }} - Pran Quiz</title>""" + BASE_CSS + """<style>.question-box{margin-bottom:25px;background:#fff;padding:28px;border-radius:20px;border-left:6px solid #fd79a8;box-shadow:0 10px 25px rgba(0,0,0,.05)}.option-label{display:block;background:#f8f9fa;padding:16px 20px;margin:12px 0;border:2px solid transparent;border-radius:12px;cursor:pointer;color:#2d3436;font-weight:600}.option-label:hover{background:#fff;border-color:#6c5ce7;transform:translateX(8px)}input[type=radio]{accent-color:#6c5ce7;margin-right:15px;transform:scale(1.4)}</style></head><body style="align-items:flex-start;padding-top:50px"><div class="container" style="max-width:850px"><div style="display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #f1f2f6;padding-bottom:15px;margin-bottom:30px"><div><h2 style="color:#6c5ce7">{{ subject_display(subject) }}</h2><p style="color:#636e72;font-weight:600">Level {{ level }} — {{ level_name(level) }}</p></div><span style="background:#ffeaa7;color:#d63031;padding:7px 18px;border-radius:20px;font-weight:700">5 Questions</span></div><form method="POST" action="/submit/{{ subject }}/{{ level }}">{% for q in questions %}<div class="question-box"><h3>{{ loop.index }}. {{ q['question'] }}</h3>{% for opt in q['options'] %}<label class="option-label"><input type="radio" name="q{{ q['id'] }}" value="{{ loop.index }}" required>{{ opt }}</label>{% endfor %}</div>{% endfor %}<button type="submit" class="btn btn-pink" style="font-size:20px;padding:18px">Complete Level {{ level }} 🏆</button></form><div style="text-align:center;margin-top:25px"><a href="/levels/{{ subject }}" style="color:#b2bec3;font-weight:600;text-decoration:none">Cancel & Go Back to Levels</a></div></div></body></html>
"""


# --- LEVEL RESULT / REVIEW PAGE ---
RESULT_HTML = """
<!DOCTYPE html><html><head><title>Level Review - Pran Quiz</title>""" + BASE_CSS + """<style>.result-card{text-align:center;max-width:560px;margin:auto}.pie-chart{width:180px;height:180px;border-radius:50%;background:conic-gradient(#00cec9 {{ percentage }}%,#f1f2f6 0);display:flex;align-items:center;justify-content:center;margin:28px auto}.pie-chart-inner{width:140px;height:140px;background:#fff;border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:31px;font-weight:800}.review-box{background:#f8f9fa;border-radius:18px;padding:18px;margin:20px 0}.star{font-size:38px;letter-spacing:5px;color:#f1c40f}</style></head><body><div class="container result-card"><h2>Level {{ level }} Completed! 🎉</h2><p style="color:#636e72;font-weight:600;font-size:18px">{{ subject_display(result['subject']) }} • {{ level_name(level) }}</p><div class="pie-chart"><div class="pie-chart-inner"><span style="color:#6c5ce7">{{ result['score'] }} <span style="font-size:19px;color:#b2bec3">/ {{ result['total'] }}</span></span><span style="font-size:16px;color:#636e72">{{ percentage }}%</span></div></div><div class="review-box"><div style="font-weight:800;font-size:19px">Your Review</div><div class="star">{{ '★'*stars }}{{ '☆'*(3-stars) }}</div><div style="font-weight:700;color:#636e72">{{ stars }} / 3 Stars</div><div style="margin-top:8px">You scored <b>{{ percentage }}%</b> in this level.</div></div>{% if next_level <= 10 %}<a href="/quiz/{{ result['subject'] }}/{{ next_level }}" class="btn btn-pink" style="padding:15px;font-size:18px">➡️ Next Level {{ next_level }}</a>{% else %}<a href="/levels/{{ result['subject'] }}" class="btn btn-pink" style="padding:15px;font-size:18px">🏆 All 10 Levels Completed</a>{% endif %}<a href="/levels/{{ result['subject'] }}" class="btn" style="padding:15px;margin-top:12px;background:#6c5ce7">📚 Back to Levels</a><a href="/leaderboard" class="btn" style="padding:15px;margin-top:12px;background:#00cec9">🏆 View Leaderboard</a><a href="/dashboard" class="btn" style="padding:15px;margin-top:12px;background:#b2bec3;color:#2d3436;box-shadow:none">🏠 Back to Dashboard</a></div></body></html>
"""

# --- ROUTES ---

@app.route('/', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username=request.form.get('username','').strip()
        if username:
            session['username']=username
            conn=get_db_connection()
            try:
                conn.execute('INSERT INTO users (username, emoji) VALUES (?, ?)',(username,'👩‍💻')); conn.commit()
            except sqlite3.IntegrityError: pass
            finally: conn.close()
            return redirect(url_for('dashboard'))
    return render_template_string(LOGIN_HTML)

@app.route('/dashboard')
def dashboard():
    if 'username' not in session: return redirect(url_for('login'))
    conn=get_db_connection(); row=conn.execute('SELECT emoji FROM users WHERE username=?',(session['username'],)).fetchone(); conn.close()
    return render_template_string(DASHBOARD_HTML,user=session['username'],user_emoji=row['emoji'] if row else '👩‍💻')

@app.route('/profile')
def profile():
    if 'username' not in session: return redirect(url_for('login'))
    conn=get_db_connection(); row=conn.execute('SELECT emoji FROM users WHERE username=?',(session['username'],)).fetchone(); conn.close()
    return render_template_string(PROFILE_HTML, user=session['username'], user_emoji=row['emoji'] if row else '👩‍💻', emojis=['👩‍💻','👨‍💻','🎓','👑','🌟','🦊','🦄','🌈'])

@app.route('/update_emoji',methods=['POST'])
def update_emoji():
    if 'username' in session:
        new_emoji=request.form.get('new_emoji')
        if new_emoji:
            conn=get_db_connection(); conn.execute('UPDATE users SET emoji=? WHERE username=?',(new_emoji,session['username'])); conn.commit(); conn.close()
    return redirect(url_for('profile'))

@app.route('/leaderboard')
def leaderboard():
    if 'username' not in session: return redirect(url_for('login'))
    conn=get_db_connection(); rows=conn.execute('SELECT r.username,r.subject,r.level,r.score,r.total,u.emoji FROM results r LEFT JOIN users u ON r.username=u.username ORDER BY r.score*1.0/r.total DESC,r.id DESC LIMIT 50').fetchall(); conn.close()
    data=[]
    for row in rows:
        pct=int((row['score']/row['total'])*100) if row['total'] else 0
        item=dict(row); item['percentage']=pct; item['stars']=stars_for_percentage(pct); data.append(item)
    return render_template_string(LEADERBOARD_HTML,data=data,subject_display=subject_display)

@app.route('/levels/<subject>')
def levels(subject):
    if 'username' not in session: return redirect(url_for('login'))
    if subject not in QUIZ_DATA: return 'Subject not found.',404
    return render_template_string(LEVELS_HTML,subject=subject,completed=completed_levels(session['username'],subject),subject_display=subject_display,level_name=level_name)

@app.route('/quiz/<subject>/<int:level>')
def quiz_level(subject,level):
    if 'username' not in session: return redirect(url_for('login'))
    if subject not in QUIZ_DATA or not 1<=level<=10: return 'Invalid subject or level.',404
    if not is_level_unlocked(session['username'],subject,level): return redirect(url_for('levels',subject=subject))
    questions=get_level_questions(subject,level)
    return render_template_string(QUIZ_HTML,subject=subject,level=level,questions=questions,subject_display=subject_display,level_name=level_name)

@app.route('/submit/<subject>/<int:level>',methods=['POST'])
def submit_level(subject,level):
    if 'username' not in session: return redirect(url_for('login'))
    if subject not in QUIZ_DATA or not 1<=level<=10: return 'Invalid subject or level.',404
    if not is_level_unlocked(session['username'],subject,level): return redirect(url_for('levels',subject=subject))
    questions=get_level_questions(subject,level); score=sum(1 for q in questions if request.form.get('q'+str(q['id']))==q['answer'])
    conn=get_db_connection(); cur=conn.cursor(); cur.execute('INSERT INTO results (username,subject,level,score,total) VALUES (?,?,?,?,?)',(session['username'],subject,level,score,5)); rid=cur.lastrowid; conn.commit(); conn.close()
    return redirect(url_for('result',result_id=rid))

@app.route('/result/<int:result_id>')
def result(result_id):
    if 'username' not in session: return redirect(url_for('login'))
    conn=get_db_connection(); res=conn.execute('SELECT * FROM results WHERE id=? AND username=?',(result_id,session['username'])).fetchone(); conn.close()
    if not res: return redirect(url_for('dashboard'))
    pct=int((res['score']/res['total'])*100) if res['total'] else 0
    return render_template_string(RESULT_HTML,result=res,percentage=pct,stars=stars_for_percentage(pct),level=res['level'],next_level=res['level']+1,subject_display=subject_display,level_name=level_name)

@app.route('/quiz/<subject>')
def old_quiz_route(subject):
    return redirect(url_for('levels',subject=subject))

@app.route('/logout')
def logout():
    session.pop('username',None); return redirect(url_for('login'))

if __name__=='__main__':
    app.run(host='0.0.0.0',port=5000,debug=True)
