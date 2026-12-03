from .rag import add_document
from .config import OPENAI_API_KEY

DEMO = '''
STUDENT PORTAL PASSWORD RESET
Students can reset their portal password using the Forgot Password link on the student portal login page. Follow the instructions sent to the registered email address. If the registered email is inaccessible, contact Student Portal Support.

FEE PAYMENT AND RECEIPTS
Students should retain the payment transaction reference. If an amount is debited but the portal does not update, do not make repeated payments until Accounts staff verify the transaction. Submit the transaction reference and payment date to Fees & Accounts. The chatbot cannot verify bank transactions or confirm payment status.

EXAMINATION AND HALL TICKETS
Students should check official examination announcements for timetable and hall-ticket information. If a hall ticket is unavailable close to an examination, contact the Academic Department or the examination office promptly.

IT SUPPORT
For campus Wi-Fi problems, check that Wi-Fi is enabled and reconnect to the official campus network. If the issue continues across devices, report the location, device type, and approximate time to IT Support.

CERTIFICATES AND ADMINISTRATION
For bonafide certificates and student identity card corrections, contact the Administration Office and provide the student registration details through the approved institutional channel.
'''
if __name__ == "__main__":
    if not OPENAI_API_KEY:
        raise SystemExit("Set OPENAI_API_KEY in backend/.env first.")
    print("Added chunks:", add_document("demo_helpdesk_faq.txt", DEMO))
