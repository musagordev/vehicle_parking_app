import os
from app import celery
from celery.schedules import crontab
from .models import User, ReservedSpots, ParkingLot
from datetime import datetime, timedelta
import csv
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from .database import db

def send_email(to, subject, body):
    sender_email = os.environ["MAIL_USERNAME"]
    sender_password = os.environ["VEHPARK_PASS"]
    try:
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = to
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'html'))
        
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        text = msg.as_string()
        server.sendmail(sender_email, to, text)
        server.quit()
    except Exception as e:
        print(e)

@celery.task
def export_reservations_csv(user_id):
    print(f"--- CSV Preparing Task Started (User ID: {user_id}) ---")
    
    user = User.query.get(user_id)
    
    if not user:
        return "User not found"
    reservations = ReservedSpots.query.filter_by(user_id=user_id).all()
    filename = f"reservations_{user_id}.csv"
    with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
        csv_writer = csv.writer(csvfile)
        
        csv_writer.writerow([
                'Reservation ID', 
                'Location Name', 
                'Spot Number', 
                'Vehicle No', 
                'Booking Time', 
                'Leaving Time', 
                'Total Fee'
            ])
        
        for res in reservations:
            spot = res.p_spot
            lot = spot.p_lot 
            lot_name = lot.prime_location_name
            spot_num = spot.spot_number
            start_time = res.parking_timestamp.strftime('%Y-%m-%d %H:%M:%S')
            end_time = res.leaving_timestamp.strftime('%Y-%m-%d %H:%M:%S') if res.leaving_timestamp else "Ongoing Reservation"
            
            csv_writer.writerow([
                            res.reserve_id,
                            lot_name,
                            spot_num,
                            res.vehicle_no,
                            start_time,
                            end_time,
                            res.total_fee or 0
                        ])
        
    print(f"--- CSV Prepared and mailed. (User ID: {user_id}) ---")
    
    return "CSV Created"

@celery.task
def daily_reminder_job():
    print("DAILY REMINDER: Process started...")
    
    users = User.query.all()
    
    for user in users:
        active_res = ReservedSpots.query.filter_by(user_id=user.id, leaving_timestamp=None).first()
        if not active_res and user.username != 'admin':
            subject = "Parking Lot Is Ready For You"
            html_content = f"""
            <html>
                <body>
                    <h2>Hello {user.full_name},</h2>
                    <p>We are waiting in you our parking locations!</p>
                    <a href="http://localhost:5173/login">Make Reservation Now!</a>
                </body>
            </html>
            """
            send_email(user.email, subject, html_content)
            
    return "Daily Reminders Sent"

@celery.task
def monthly_report_job():
    print("MONTHLY REPORT: Process Started...")
    
    users = User.query.all()
    
    today = datetime.today()
    first = today.replace(day=1)
    last_month = first - timedelta(days=1)
    start_date = last_month.replace(day=1)
    end_date = last_month
    
    for user in users:
        if user.username != 'admin':
            monthly_reservations = ReservedSpots.query.filter(
                ReservedSpots.user_id == user.id,
                ReservedSpots.parking_timestamp >= start_date,
                ReservedSpots.parking_timestamp <= end_date
            ).all()

            total_spent = sum(res.total_fee if res.total_fee else 0 for res in monthly_reservations)
            booking_count = len(monthly_reservations)
            
            html_report_row = ""
            
            for res in monthly_reservations:
                lot_name = res.p_spot.p_lot.prime_location_name
                date_str = res.parking_timestamp.strftime("%d-%m-%Y")
                html_report_row += f"""
                <tr>
                    <td>{date_str}</td>
                    <td>{lot_name}</td>
                    <td>${res.total_fee or 0}</td>
                </tr>
                """
            html_report = f"""
                <html>
                    <body style="font-family: Arial, sans-serif;">
                        <h2 style="color: #2c3e50;">Dear {user.full_name}, Your Monthly Report</h2>
                        <p>Last month ({last_month.strftime('%B %Y')}) details of your parking lot usage:</p>
                        
                        <div style="background: #f4f4f4; padding: 15px; border-radius: 5px; margin-bottom: 20px;">
                            <p><strong>Total Reservation:</strong> {booking_count} Adet</p>
                            <p><strong>Total Spending:</strong> <span style="color: #27ae60; font-size: 1.2em; font-weight: bold;">{total_spent} TL</span></p>
                        </div>

                        <table border="1" cellpadding="10" cellspacing="0" style="border-collapse: collapse; width: 100%;">
                            <tr style="background-color: #34495e; color: white;">
                                <th>Date</th>
                                <th>Location</th>
                                <th>Total Fee</th>
                            </tr>
                            {html_report_row}
                        </table>
                        
                    </body>
                </html>
                """
            send_email(user.email, "Monthly Report", html_report)
                
            print(f" -> Report Prepared: {user.username}")
    
    return "Monthly Reports Sent"
