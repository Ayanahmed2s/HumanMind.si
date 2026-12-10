from pathlib import Path

FILES = {
"HR/leave_policy.txt": """Annual leave: Full-time employees receive 24 days of paid annual leave per calendar year. Leave must be requested at least two weeks in advance through the HR portal and approved by the line manager. Up to 5 unused days can be carried over into the next year; any further unused days expire on 31 March.

Sick leave: Employees receive 10 days of paid sick leave per year. A doctor's note is required if the absence lasts more than 3 consecutive days. Employees should notify their manager before 9am on the first day of absence.

Parental leave: Primary caregivers are entitled to 16 weeks of paid parental leave, and secondary caregivers to 6 weeks. Leave can start up to 4 weeks before the expected birth or adoption date and must be taken within 12 months.

Public holidays: The company observes 12 public holidays per year, listed on the HR portal. Employees who must work on a public holiday receive a day off in lieu within 30 days.""",

"HR/onboarding.txt": """Week one: New hires receive their laptop and building badge on day one. HR runs an orientation session every Monday at 10am in Meeting Room 2. New hires must complete the security awareness training and sign the code of conduct by Friday of their first week.

Buddy system: Each new hire is paired with a buddy from their team who answers day-to-day questions during the first 90 days. The line manager holds check-in meetings at the end of week one, month one and month three.

Probation: The probation period lasts 6 months. During probation, either side can end employment with one week's notice. A formal review takes place in the fifth month to confirm the role.""",

"IT/vpn_guide.txt": """VPN usage: All employees must connect to the company VPN when working from home or from any public network. Install the VPN client from the IT self-service portal and sign in with your company email and multi-factor code. The VPN disconnects automatically after 12 hours of use and must be reconnected.

Troubleshooting: If the VPN will not connect, first check your internet connection and restart the client. If the problem continues, raise a ticket on the IT help desk with the error message and a screenshot. Do not share your VPN credentials with anyone.

Passwords: Passwords must be at least 14 characters and are changed every 180 days. Reusing any of your last 10 passwords is not allowed. If you forget your password, reset it through the self-service portal or call the help desk on extension 4400.""",

"IT/equipment.txt": """Laptops are replaced every three years. Employees can request an early replacement if the device is faulty, by raising a ticket with the IT help desk. Lost or stolen devices must be reported to IT within 24 hours so they can be locked remotely. Employees may request one external monitor and one keyboard and mouse set for home working. Personal USB drives must not be used to store company data. Software that is not on the approved list needs written approval from IT security before it is installed.""",

"Finance/expenses.txt": """Submitting expenses: Expense reports are due by the 5th of each month for the previous month's costs. Submit them in the finance portal with a photo of each receipt. Claims without a receipt are rejected unless the amount is under $25.

Limits: Meals while travelling are reimbursed up to $60 per day. Hotel stays are reimbursed up to $180 per night and must be booked through the company travel desk. Flights must be economy class for journeys under 6 hours. Any single expense above $500 needs prior approval from the department head.

Payment: Approved claims are paid with the next monthly payroll, usually on the 28th. Rejected claims are returned with a reason and can be resubmitted once.""",

"General/cafeteria.txt": """The office cafeteria is open Monday to Friday from 8am to 3pm. Breakfast is served until 10:30am and lunch from 12pm to 2:30pm. Vegetarian and vegan options are available every day. The cafeteria is closed on public holidays. Coffee machines on each floor are free to use at all times.""",
}

for rel, text in FILES.items():
    path = Path("docs") / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print("Wrote", path)