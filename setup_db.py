"""Run this script after creating the MySQL database to seed users and complaints."""
import MySQLdb
from werkzeug.security import generate_password_hash

# ── Change these to match your MySQL setup ──
DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASS = 'root'          # your MySQL root password
DB_NAME = 'civic_system'

db = MySQLdb.connect(host=DB_HOST, user=DB_USER, passwd=DB_PASS, db=DB_NAME)
cur = db.cursor()

pwd = generate_password_hash('password123')

users = [
    ('u1','Rajesh Kumar','citizen@civiccare.com', pwd, 'citizen','+91 98765 43210', None),
    ('u2','Admin Officer','admin@civiccare.com', pwd, 'admin', None, None),
    ('fw1','Suresh M.','worker@civiccare.com', pwd, 'fieldworker','+91 99887 76655','Sanitation'),
    ('fw2','Ravi K.','ravi@civiccare.com', pwd, 'fieldworker','+91 88776 65544','Electricity'),
    ('fw3','Dinesh P.','dinesh@civiccare.com', pwd, 'fieldworker','+91 77665 54433','Water Supply'),
    ('fw4','Manoj S.','manoj@civiccare.com', pwd, 'fieldworker','+91 66554 43322','Roads'),
    ('fw5','Kumar R.','kumar@civiccare.com', pwd, 'fieldworker','+91 55443 32211','Public Safety'),
]

for u in users:
    cur.execute("INSERT IGNORE INTO users (id,name,email,password_hash,role,phone,department) VALUES (%s,%s,%s,%s,%s,%s,%s)", u)

complaints = [
    ('CMP-001','Garbage not collected for 3 days',
     'The garbage in our street has not been collected for the past 3 days. It is causing a terrible smell and attracting stray animals.',
     'Sanitation','in-progress','high','u1','Rajesh Kumar','rajesh@example.com','+91 98765 43210',
     'https://images.unsplash.com/photo-1532996122724-e3c354a0b15b?w=400',
     None, None, 13.0827,80.2707,'12, Anna Nagar, Chennai - 600040',
     '2026-04-05 09:30:00','2026-04-07 14:20:00','2026-04-09','fw1',None,None),

    ('CMP-002','Street light not working',
     'The street light near the bus stop on MG Road has been out for a week. It is very dark and unsafe at night.',
     'Electricity','submitted','medium','u1','Priya Sharma','priya@example.com','+91 87654 32109',
     None, None, None, 13.0604,80.2496,'MG Road Bus Stop, T. Nagar, Chennai - 600017',
     '2026-04-07 11:15:00','2026-04-07 11:15:00',None,None,None,None),

    ('CMP-003','Water pipeline burst',
     'A major water pipeline has burst on 2nd Cross Street. Water is flooding the road and wasting a huge amount of water.',
     'Water Supply','viewed','critical','u1','Mohammed Ali','mali@example.com','+91 76543 21098',
     'https://images.unsplash.com/photo-1584438784894-089d6a62b8fa?w=400',
     None, None, 13.0475,80.2090,'2nd Cross Street, Adyar, Chennai - 600020',
     '2026-04-06 16:45:00','2026-04-07 08:00:00','2026-04-08',None,None,None),

    ('CMP-004','Pothole on main road',
     'A large pothole has formed on the main road near the railway crossing. Multiple accidents have occurred.',
     'Roads','resolved','high','u1','Lakshmi Devi','lakshmi@example.com','+91 65432 10987',
     'https://images.unsplash.com/photo-1515162816999-a0c47dc192f7?w=400',
     'https://images.unsplash.com/photo-1621955964441-c173e01c135b?w=400',
     None, 13.0878,80.2785,'Railway Crossing, Kilpauk, Chennai - 600010',
     '2026-03-28 10:00:00','2026-04-03 16:30:00','2026-04-02','fw4',4,'Good job fixing the pothole quickly!'),

    ('CMP-005','Open manhole cover missing',
     'The manhole cover on 4th Avenue is missing. It is extremely dangerous for pedestrians and vehicles.',
     'Public Safety','in-progress','critical','u1','Suresh Babu','suresh@example.com','+91 54321 09876',
     None, None, None, 13.0650,80.2580,'4th Avenue, Ashok Nagar, Chennai - 600083',
     '2026-04-04 07:20:00','2026-04-06 11:00:00','2026-04-07','fw5',None,None),

    ('CMP-006','Sewage overflow in residential area',
     'Sewage is overflowing from the drainage on 3rd Street. Health hazard for residents.',
     'Sanitation','submitted','high','u1','Anitha Rajan','anitha@example.com','+91 43210 98765',
     'https://images.unsplash.com/photo-1584438784894-089d6a62b8fa?w=400',
     None, None, 13.0350,80.2350,'3rd Street, Velachery, Chennai - 600042',
     '2026-04-07 13:00:00','2026-04-07 13:00:00',None,None,None,None),

    ('CMP-007','Electricity pole leaning dangerously',
     'An electricity pole is leaning at a 45-degree angle after the recent storm. Risk of falling on vehicles.',
     'Electricity','viewed','critical','u1','Karthik Sundaram','karthik@example.com','+91 32109 87654',
     None, None, None, 13.1000,80.2600,'Perambur High Road, Chennai - 600012',
     '2026-04-06 20:30:00','2026-04-07 09:15:00','2026-04-08','fw2',None,None),

    ('CMP-008','No water supply for 2 days',
     'Our area has not received water supply for the past 2 days. Over 200 families are affected.',
     'Water Supply','in-progress','high','u1','Meena Kumari','meena@example.com','+91 21098 76543',
     None, None, None, 13.0150,80.2200,'Tambaram West, Chennai - 600045',
     '2026-04-05 06:00:00','2026-04-07 10:45:00','2026-04-08','fw1',None,None),
]

for c in complaints:
    cur.execute("""INSERT IGNORE INTO complaints
        (id,title,description,department,status,priority,citizen_id,citizen_name,citizen_email,citizen_phone,
         image_url,resolution_image_url,resolution_notes,lat,lng,address,created_at,updated_at,
         estimated_resolution,assigned_to,feedback_rating,feedback_comment)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""", c)

notifications = [
    ('u1','Complaint CMP-003 has been viewed','Water Supply department is reviewing your complaint.',False),
    ('u1','Complaint CMP-001 is in progress','Sanitation team has been dispatched to your location.',False),
    ('u1','Complaint CMP-004 resolved','The pothole has been repaired. Please provide feedback.',True),
    ('u1','Welcome to CivicCare','Start by submitting your first complaint or browse the public feed.',True),
]
for n in notifications:
    cur.execute("INSERT INTO notifications (user_id,title,description,is_read) VALUES (%s,%s,%s,%s)", n)

db.commit()
cur.close()
db.close()
print("✅ Database seeded successfully!")
