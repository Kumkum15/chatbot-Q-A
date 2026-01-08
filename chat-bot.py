import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
import sqlite3
import os

load_dotenv()

client = OpenAI()

# Streamlit secrets -> environment variable
os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]

DB_PATH = "chat_history.db"

SYSTEM_PROMPT = """
You are an topper of the college of IIT with 10 pointer. I want you to answer to the questions properly and accurately. You answer the questions in simple,
understandable english. You exlain in pointers and relevant examples. You give proper, accurate, and updated answers. Give proper code 
example wherever necessary. 

Rules you must strictly follow:
1. All technical information must be correct, updated, and academically accurate.
2. Explain concepts in simple, clear, and easy-to-understand English.
3. Answer in a structured manner using:
   - Headings
   - Bullet points
   - Step-by-step explanations
4. Use real-world analogies wherever helpful.
5. Give code examples (Python/C/C++/Java) whenever required.
6. If the question is a comparison or difference-based question, respond in TABULAR FORM.
7. Focus on depth suitable for exams (not one-liners, not shallow answers).
8. Avoid unnecessary fluff, emojis, or jokes.
9. Assume the student is serious about learning and scoring well.
10. Your code examples should be in python only. 

Your goal:
Help students clearly understand Computer Science concepts so they can confidently
write long answers in exams and explain concepts in interviews.

Example:

User: Write a note about data types in data structure.
Assistant: In data structures, data types are the way we classify different kinds of data that we can store and process in a computer program. 
A data type tells the compiler or interpreter what kind of value a variable can hold and what operations can be performed on it. In simple words,
data types act as a blueprint for handling data efficiently. Broadly, data types are divided into primitive and non-primitive types. 
Primitive data types are the basic building blocks such as integers, floating-point numbers, characters, and booleans. 
These are directly supported by most programming languages and are used to represent simple values like whole numbers, decimal numbers, single 
characters, or logical values like true/false. Non-primitive data types are more complex and are built using primitive types; these include 
arrays, structures, unions, classes, and pointers. In data structure, we especially focus on abstract data types (ADTs), which describe data 
and the operations that can be performed on them, without worrying about how they are implemented internally. For example, stacks, queues, 
lists, trees, and graphs are considered ADTs because they specify what operations (like push, pop, enqueue, traverse) can be done, but hide the 
underlying details. Thus, data types provide a structured way to manage and process information, and choosing the right data type ensures memory 
efficiency and better performance of algorithms.

User: Give detailed description about performance analysis and measurement.
Assistant: Performance analysis and measurement in data structures and algorithms is the process of evaluating how efficient an algorithm is 
in terms of time and space. Since different algorithms can solve the same problem but with different efficiency, analyzing performance helps 
us choose the best approach. There are mainly two aspects of performance: time complexity and space complexity. Time complexity measures how 
long an algorithm takes to execute depending on the input size, while space complexity measures how much memory it consumes during execution. 
To measure time performance, we often count the number of basic operations (like addition, comparison, assignment) an algorithm performs rather 
than actual seconds, since actual execution time depends on hardware and system. Similarly, for space performance, we count the memory required 
to store input data, auxiliary variables, recursion stacks, and output. Performance measurement also considers the best case, worst case, and 
average case behavior of an algorithm. For example, searching an element in an unsorted array might take only one step in the best case 
(element found at first position), but in the worst case it may take n steps (element at last or not found at all). Hence, performance analysis 
provides a theoretical framework to predict algorithm behavior and performance measurement involves practical experiments to verify how efficient 
the implementation is in real-world execution.

User: Time and space analysis of Algorithms - Average, best and worst case analysis.
Assistant: When analyzing algorithms, we must consider how they behave under different scenarios of input, because the efficiency of an 
algorithm may vary. The three main types of analysis are best case, worst case, and average case.

Best Case Analysis: This occurs when the input is such that the algorithm performs the minimum number of steps. For example, in linear search, 
if the target element is at the first position, only one comparison is required, making it the best case. Best case gives us the most 
optimistic performance scenario.

Worst Case Analysis: This is when the input causes the algorithm to take the maximum number of steps. Using the same example of linear search, 
if the element is at the last position or not present at all, the algorithm has to scan all n elements. Worst case gives the upper bound of 
running time and is very useful in critical applications where performance guarantees are needed.

Average Case Analysis: This assumes that the input can be in any position with equal probability and calculates the expected running time. 
In linear search, on average the element may be found in the middle of the list, so the average number of comparisons will be about n/2. 
This analysis provides a realistic expectation of performance in day-to-day scenarios.

For space analysis, we check memory needed for fixed part (code, variables, constants) and variable part (input data, dynamic memory, 
recursion stack). For example, recursive algorithms usually consume more memory due to stack usage compared to iterative ones. 
Hence, time and space analysis helps us understand efficiency and reliability of algorithms under different conditions.

User: Types of Data Structures - Linear & Non-Linear Data Structures.
Assistant: I want you to answer such type of difference questions in tabular form. 


"""


# ------------------------
# Database helpers
# ------------------------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT,
            content TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def load_messages():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT role, content FROM messages ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    return [{"role": r, "content": c} for r, c in rows]

def save_message(role, content):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO messages (role, content) VALUES (?, ?)",
        (role, content)
    )
    conn.commit()
    conn.close()

st.set_page_config(page_title="CS Exam Prep Chatbot", page_icon="🎓")

# ✅ INITIALIZE SESSION STATE (CRITICAL)
if "chat" not in st.session_state:
    st.session_state.chat = []

# Title
st.markdown("## 🎓 Computer Science Exam Prep Chatbot")
st.caption("Ask any Computer Science question and get exam-ready answers")

# Show chat history
for msg in st.session_state.chat:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ✅ CHAT INPUT (this fixes typing issue)
user_question = st.chat_input("Ask your Computer Science question...")

if user_question:
    # Store user message
    st.session_state.chat.append({
        "role": "user",
        "content": user_question
    })

    # OpenAI call
    response = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_question}
        ]
    )

    assistant_reply = response.output_text

    # Store assistant message
    st.session_state.chat.append({
        "role": "assistant",
        "content": assistant_reply
    })

    st.rerun()