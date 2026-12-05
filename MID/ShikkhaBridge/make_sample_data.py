"""Regenerates the fictional sample data files in data/."""
import json, os
from config import DATA_DIR, SUBJECTS

students = [
 ("S001","Rahim Uddin",9,"Gazipur",9000,62,(55,38,28,35,50),["Scholarship","Tutoring"]),
 ("S002","Nusrat Jahan",8,"Dhaka",14000,88,(72,65,58,61,70),["Learning Materials"]),
 ("S003","Tanvir Hasan",10,"Sylhet",8000,55,(40,30,25,32,45),["Scholarship","Tutoring","Counselling"]),
 ("S004","Mim Akter",7,"Rajshahi",18000,92,(80,76,85,78,82),["Mentorship"]),
 ("S005","Sabbir Ahmed",9,"Khulna",12000,74,(60,45,42,50,55),["Tutoring","Digital Access"]),
 ("S006","Farzana Islam",11,"Barishal",10000,80,(66,52,48,55,60),["Scholarship"]),
 ("S007","Imran Khan",6,"Rangpur",7500,70,(58,40,36,44,52),["Learning Materials","Scholarship"]),
 ("S008","Sumaiya Rahman",12,"Cumilla",20000,95,(85,79,88,82,84),["Mentorship"]),
 ("S009","Kamal Hossain",10,"Bogura",9500,66,(48,35,30,38,46),["Tutoring","Scholarship"]),
 ("S010","Lamia Chowdhury",8,"Dhaka",11000,83,(70,60,55,64,68),["Digital Access"]),
 ("S011","Arif Mahmud",11,"Gazipur",13000,58,(52,41,35,40,47),["Counselling","Tutoring"]),
 ("S012","Rima Khatun",7,"Sylhet",8500,78,(64,50,45,52,58),["Scholarship","Learning Materials"]),
]
res = [
 ("R001","Rural Merit Stipend","Scholarship","Sample Education Trust",6,12,12000,"2027-03-31","","Monthly stipend for low-income students."),
 ("R002","Class 9-10 Math Remedial Classes","Tutoring","Community Study Circle",9,10,None,"","Math","Free weekend math support."),
 ("R003","English Language Support Club","Tutoring","Community Study Circle",6,12,None,"","English","Reading and speaking practice."),
 ("R004","Free Textbook & Stationery Pack","Learning Materials","Sample Book Bank",6,10,15000,"2027-01-15","","Yearly pack of books and stationery."),
 ("R005","Science Lab Help Sessions","Tutoring","Sample Science Club",8,12,None,"","Science","Practical science revision."),
 ("R006","Peer Mentorship Program","Mentorship","Sample Alumni Network",7,12,None,"","","Older students guide younger students."),
 ("R007","Student Counselling Sessions","Counselling","Sample Wellbeing Center",6,12,None,"","","Study stress and motivation support."),
 ("R008","Shared Tablet Lending Library","Digital Access","Sample Digital Library",8,12,14000,"","","Borrow a tablet for online lessons."),
 ("R009","SSC Exam Fee Waiver Grant","Scholarship","Sample Education Trust",9,10,10000,"2027-02-28","","Covers exam registration fees."),
 ("R010","Winter Scholarship 2026 (closed)","Scholarship","Sample Foundation",6,12,20000,"2026-09-30","","Example of an expired opportunity."),
]
os.makedirs(DATA_DIR, exist_ok=True)
with open(os.path.join(DATA_DIR, "students.json"), "w", encoding="utf-8") as f:
    json.dump([{"student_id":a,"name":b,"class_level":c,"district":d,"monthly_income":e,"attendance":g,
                "scores":dict(zip(SUBJECTS,h)),"needs":i} for a,b,c,d,e,g,h,i in students], f, indent=2)
keys = ("resource_id","title","category","provider","min_class","max_class","max_income","deadline","target_subject","description")
with open(os.path.join(DATA_DIR, "resources.json"), "w", encoding="utf-8") as f:
    json.dump([dict(zip(keys, r)) for r in res], f, indent=2)
print("Sample data written.")
