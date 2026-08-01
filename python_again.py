#Support Ticket Analytics

import csv, sqlite3, os
from fpdf import FPDF

conn = sqlite3.connect("support_practice.db")

cursor = conn.cursor()

command_init = """CREATE TABLE IF NOT EXISTS
tickets(ticket_id INTEGER PRIMARY KEY, 
customer TEXT,
category TEXT,
priority TEXT,
status TEXT,
response_time_minutes INTEGER,
agent TEXT
)"""
command_insert = """
INSERT INTO tickets ()
VALUES (?)
"""
cursor.execute(command_init)


with open("tickets.csv", 'r') as file:
    csv_reader = csv.DictReader(file)
    
    for row in csv_reader:
        cursor.execute(
            """
            INSERT INTO tickets
            VALUES (?,?,?,?,?,?,?)
            """,
            tuple(row.values())
        )

commands_list = []

#How many tickets are there?
commands_list.append("""
                SELECT COUNT(*)
                FROM tickets
                """)

#How many tickets are open?
commands_list.append("""
                SELECT * FROM tickets 
                WHERE status = "Open"
""")

#How many high priority tickets do we have?
commands_list.append("""
                SELECT COUNT(*) 
                FROM tickets 
                WHERE priority ="High" """)

#How many tickets does each customer have?
commands_list.append("""
                SELECT customer, COUNT(*) as num_of_tickets
                FROM tickets
                GROUP BY (customer) """)

#Which agent closed the most tickets?
commands_list.append("""
                SELECT agent, COUNT(*) as num_of_tickets
                FROM tickets
                WHERE status = "Closed"
                GROUP BY agent
                ORDER BY num_of_tickets DESC
                LIMIT 1
                """)

#What if 2 agents are tied at amount of closed tickets?
# command_6 = cursor.execute("""
#                 SELECT agent, COUNT(*) as num_of_tickets
#                 FROM tickets
#                 WHERE status = "Closed"
#                 GROUP BY agent
#                 HAVING COUNT(*) = (
#                 SELECT MAX(ticket_count)
#                 FROM (
#                     SELECT COUNT(*) AS ticket_count
#                     FROM tickets
#                     WHERE status = "Closed"
#                     GROUP BY agent)
#                     )
#                 """)

#What is the avg response time?
commands_list.append("""
                SELECT AVG(response_time_minutes)
                FROM tickets
                """)

avg_response_time = cursor.fetchall()

#Ticket with the longest response time?
commands_list.append("""
                SELECT *
                FROM tickets
                ORDER BY response_time_minutes DESC
                LIMIT 1
                """)

longest_response_time = cursor.fetchall()

#Tickets IDs of tickets that are currently open
commands_list.append("""
                SELECT ticket_id
                FROM tickets
                WHERE status = "Open"
                """)

print(commands_list[0])


print("=== Tickets Analytics Report ===")
print("\nChoose reports to generate: ")
print("1. Total amount of tickets")
print("2. Total of open tickets")
print("3. Total high priority tickets")
print("4. Total tickets each customer has")
print("5. Agent who closed the most tickets")
print("6. Avg response time")
print("7. Longest response time")
print("8. Tickets currently opened")
print("9. Print Full Report")
user_input = (input("\nEnter Choises(ex: 3,5,6): "))

choices_list = [int(x) for x in user_input.split(",")]

def create_pdf():
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.add_page()

    pdf.set_font("Helvetica", style="B", size=24)
    pdf.cell(w=0, h=10, text="Tickets Report", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(10)

    for i in choices_list:
        cursor.execute(commands_list[i-1])
        result = cursor.fetchall()
        pdf.multi_cell(w=0,h=8,text=f"{result}")
        pdf.ln(10)

    pdf.output("results.pdf")
        


create_pdf()





