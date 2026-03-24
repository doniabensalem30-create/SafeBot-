
import cv2
import dlib
import face_recognition
import numpy as np
import os
import csv
import time
import argparse
import urllib.request
from datetime import datetime, date
from pathlib import Path

from models.
from models.face_data import FaceData

# ─── CONFIG ───────────────────────────────────────────────
PHOTOS_DIR      = "photos"
LOG_FILE        = "attendance_log.csv"
MODELS_DIR      = "models"
TOLERANCE       = 0.3
FRAME_SKIP      = 2
MIN_FACE_SIZE   = 80
COOLDOWN_SEC    = 30
DISPLAY_W       = 1280
DISPLAY_H       = 720

SHAPE_PRED_PATH = os.path.join(MODELS_DIR, "shape_predictor_68_face_landmarks.dat")
FACE_REC_PATH   = os.path.join(MODELS_DIR, "dlib_face_recognition_resnet_model_v1.dat")
SHAPE_PRED_URL  = "http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2"
FACE_REC_URL    = "http://dlib.net/files/dlib_face_recognition_resnet_model_v1.dat.bz2"

SUPPORTED_EXTS  = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

# Colors BGR
GREEN  = (50, 205, 50)
RED    = (50, 50, 220)
YELLOW = (0, 200, 255)
WHITE  = (255, 255, 255)
BLACK  = (0, 0, 0)
CYAN   = (220, 200, 0)
ORANGE = (0, 140, 255)



def download_models():
    import bz2
    os.makedirs(MODELS_DIR, exist_ok=True)

    def fetch(url, dest):
        bz2_path = dest + ".bz2"
        if os.path.exists(dest):
            print(f"  ✓ Already exists: {os.path.basename(dest)}")
            return
        print(f"  ↓ Downloading {os.path.basename(dest)} ...")
        urllib.request.urlretrieve(url, bz2_path)
        print(f"  ⟳ Extracting ...")
        with bz2.open(bz2_path, "rb") as fin, open(dest, "wb") as fout:
            fout.write(fin.read())
        os.remove(bz2_path)
        print(f"  ✓ Done!\n")

    print("\n[Downloading dlib models]")
    fetch(SHAPE_PRED_URL, SHAPE_PRED_PATH)
    fetch(FACE_REC_URL,   FACE_REC_PATH)
    print("All models ready!\n")


def parse_name(filename):

    stem = Path(filename).stem
    import re
    stem = re.sub(r'^[A-Za-z0-9]{1,8}_', '', stem)
    name = stem.replace("_", " ").replace("-", " ").strip().title()
    return name


def load_employees(detector, predictor, face_rec_model):
    photos_path = Path(PHOTOS_DIR)
    if not photos_path.exists():
        photos_path.mkdir()
        print(f"  [!] Created '{PHOTOS_DIR}/' folder. Add employee photos there.")
        return []

    employees = []
    photo_files = [f for f in photos_path.iterdir()
                   if f.suffix.lower() in SUPPORTED_EXTS]

    if not photo_files:
        print(f"  [!] No photos found in '{PHOTOS_DIR}/'. Add .jpg/.png files.")
        return []

    print(f"\n[Loading {len(photo_files)} photos from '{PHOTOS_DIR}/']")
    for photo_path in sorted(photo_files):
        img = cv2.imread(str(photo_path))
        if img is None:
            print(f"  [skip] Cannot read: {photo_path.name}")
            continue

        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        rects = detector(rgb, 1)

        if len(rects) == 0:
            print(f"  [skip] No face found in: {photo_path.name}")
            continue

        if len(rects) > 1:
            print(f"  [warn] Multiple faces in {photo_path.name}, using largest")
            rects = [max(rects, key=lambda r: (r.right()-r.left())*(r.bottom()-r.top()))]

        try:
            shape    = predictor(rgb, rects[0])
            encoding = np.array(face_rec_model.compute_face_descriptor(rgb, shape, num_jitters=2))
        except Exception as e:
            print(f"  [skip] Encoding failed for {photo_path.name}: {e}")
            continue

        name = parse_name(photo_path.name)
        employees.append({
            "name":     name,
            "file":     photo_path.name,
            "encoding": encoding
        })
        print(f"  ✓ {name:25s} ← {photo_path.name}")

    print(f"\n[✓] Loaded {len(employees)} employees.\n")
    return employees


def identify(encoding, employees, encodings_matrix):
    if encodings_matrix is None or len(employees) == 0:
        return None, 1.0
    distances = np.linalg.norm(encodings_matrix - encoding, axis=1)
    idx  = np.argmin(distances)
    dist = distances[idx]
    if dist <= TOLERANCE:
        return employees[idx], dist
    return None, dist



def init_log():
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Name", "Photo File", "Time IN", "Time OUT"])


def get_today_records():
    today = date.today().isoformat()
    records = {}
    if not os.path.exists(LOG_FILE):
        return records
    with open(LOG_FILE, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["Date"] == today:
                records[row["Name"]] = {
                    "time_in":  row["Time IN"],
                    "time_out": row["Time OUT"],
                    "file":     row["Photo File"]
                }
    return records


def mark_log(name, photo_file):
    today   = date.today().isoformat()
    now     = datetime.now().strftime("%H:%M:%S")
    records = get_today_records()

    if name not in records:
        with open(LOG_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([today, name, photo_file, now, ""])
        return "IN", now
    elif records[name]["time_out"] == "":
        rows = []
        with open(LOG_FILE, "r") as f:
            rows = list(csv.reader(f))
        for i, row in enumerate(rows):
            if i == 0:
                continue
            if row[0] == today and row[1] == name and row[4] == "":
                rows[i][4] = now
                break
        with open(LOG_FILE, "w", newline="") as f:
            csv.writer(f).writerows(rows)
        return "OUT", now
    else:
        return "ALREADY", records[name]["time_out"]


def draw_rounded_rect(img, pt1, pt2, color, r=12, t=2):
    x1,y1 = pt1; x2,y2 = pt2
    cv2.line(img,  (x1+r,y1),(x2-r,y1), color, t)
    cv2.line(img,  (x1+r,y2),(x2-r,y2), color, t)
    cv2.line(img,  (x1,y1+r),(x1,y2-r), color, t)
    cv2.line(img,  (x2,y1+r),(x2,y2-r), color, t)
    cv2.ellipse(img,(x1+r,y1+r),(r,r),180,  0, 90,color,t)
    cv2.ellipse(img,(x2-r,y1+r),(r,r),270,  0, 90,color,t)
    cv2.ellipse(img,(x1+r,y2-r),(r,r), 90,  0, 90,color,t)
    cv2.ellipse(img,(x2-r,y2-r),(r,r),  0,  0, 90,color,t)


def put_text_bg(img, text, pos, color=GREEN, scale=0.55, thick=1):
    font = cv2.FONT_HERSHEY_DUPLEX
    (tw,th), bl = cv2.getTextSize(text, font, scale, thick)
    x,y = pos
    cv2.rectangle(img,(x-3,y-th-3),(x+tw+3,y+bl+1),(0,0,0),-1)
    cv2.putText(img, text,(x,y), font, scale, color, thick, cv2.LINE_AA)


def draw_hud(frame, n_emp, fps):
    h,w = frame.shape[:2]
    now = datetime.now().strftime("%Y-%m-%d   %H:%M:%S")
    cv2.rectangle(frame,(0,0),(w,44),(15,15,15),-1)
    cv2.putText(frame,"AI FACE ATTENDANCE",(12,30),
                cv2.FONT_HERSHEY_DUPLEX,0.75,CYAN,2,cv2.LINE_AA)
    cv2.putText(frame,now,(w-310,30),
                cv2.FONT_HERSHEY_DUPLEX,0.55,WHITE,1,cv2.LINE_AA)
    cv2.rectangle(frame,(0,h-40),(w,h),(15,15,15),-1)
    cv2.putText(frame,"[R] Reload photos   [S] Show log   [Q] Quit",
                (12,h-13),cv2.FONT_HERSHEY_DUPLEX,0.48,YELLOW,1,cv2.LINE_AA)
    cv2.putText(frame,f"Employees: {n_emp}  |  FPS: {fps:.1f}",
                (w-230,h-13),cv2.FONT_HERSHEY_DUPLEX,0.48,WHITE,1,cv2.LINE_AA)


def draw_log_panel(frame, records):
    h,w = frame.shape[:2]
    pw = 380; x0 = w-pw-8
    rows = list(records.items())
    panel_h = min(30 + len(rows)*26 + 14, h-100)
    cv2.rectangle(frame,(x0,50),(w-8,50+panel_h),(10,10,10),-1)
    cv2.putText(frame,f"TODAY  {date.today()}",(x0+8,70),
                cv2.FONT_HERSHEY_DUPLEX,0.46,CYAN,1,cv2.LINE_AA)
    for i,(name,data) in enumerate(rows[:20]):
        tout = data["time_out"] or "  --:--:--"
        line = f"{name[:16]:<16}  {data['time_in']}  {tout}"
        color = GREEN if data["time_out"] else ORANGE
        cv2.putText(frame,line,(x0+8,96+i*26),
                    cv2.FONT_HERSHEY_DUPLEX,0.42,color,1,cv2.LINE_AA)



class FlashMsg:
    def __init__(self):
        self.msg   = ""
        self.color = GREEN
        self.until = 0

    def set(self, msg, color=GREEN, duration=2.5):
        self.msg   = msg
        self.color = color
        self.until = time.time() + duration

    def draw(self, frame):
        if time.time() < self.until:
            h,w = frame.shape[:2]
            put_text_bg(frame, self.msg, (w//2-200, h//2),
                        self.color, scale=0.85, thick=2)



def register_face(employee_id,detector,predictor,face_rec):
    emp=Employee.get_by_id(employee_id)
    if not emp :
        print(f"Employee ID{employee_id}not found")
        return
    print(f"Employee ID{employee_id} ,Employee name{emp.first_name} registered")
    print(f"Press SPASE to capture Or Q to quit")

    os.makedirs(Path.home(), exist_ok=True)
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Unable to open camera.")
        return
    captured_enc =None
    captured_path=None

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        rgb=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rects =detector.detect(rgb,0)
        for rect in rects:
            l,t,r,b=rect.left(),rect.top(),rect.right(),rect.bottom()
            cv2.rectangle(frame,(l,b),(r,b),(0,0,255),2)

        status=f"Face detected:{len(rects)}"
        cv2.putText(frame,status,(10,30),cv2.FONT_HERSHEY_DUPLEX,0.7,(0,255,0),2)
        cv2.putText(frame,"SPACE=Capture  or Q=Quit", (10,frame.shape(0)-15), cv2.FONT_HERSHEY_DUPLEX, 0.5, (0, 255, 200), 2)
        cv2.imshow("Face Attendance", frame)
        key = cv2.waitKey(1) & 0xFF
        if key==ord("q"):
            break

        elif key==ord(" "):
            if not rects:
                print("No face detected,Try again")
                continue
            rect=max(rects,key=lambda r:(r.right()-r.left())*(r.bottom()-r.top()))
            shape=predictor.predict(rect)
            enc =np.array(face_rec.compute_face_descriptor(rgb,shape,num_jitters=5))
            safe_name=f"{emp.first_name}_{emp.last_name}".replace(" ","_")
            img_path=os.path.join(PHOTOS_DIR,f"EMP{employee_id:03d}_{safe_name}.jpg")
            cv2.imwrite(img_path,frame)
            captured_enc=enc
            captured_path=img_path
            print(f"Face captured: {img_path}")
            break

    cap.release()
    cv2.destroyAllWindows()
    if captured_enc is None:
        print("No face registred")
        return
    enc_str=",".join(f"{v:.6f}" for v in captured_enc)
    fd=FaceData.create(employee_id,enc_str,captured_path)
    print(f"Face encoding saved to database (Face ID:{fd.face_id})  ")
def run():
    if not os.path.exists(SHAPE_PRED_PATH) or not os.path.exists(FACE_REC_PATH):
        print("\n[ERROR] dlib models not found.")
        print("  Run first:  python face_attendance.py --download-models\n")
        return


    print("[Loading] dlib face detector ...")
    detector  = dlib.get_frontal_face_detector()
    print("[Loading] 68-point shape predictor ...")
    predictor = dlib.shape_predictor(SHAPE_PRED_PATH)
    print("[Loading] ResNet face recognition model ...")
    face_rec  = dlib.face_recognition_model_v1(FACE_REC_PATH)
    print("[✓] Models loaded!\n")


    init_log()
    employees = load_employees(detector, predictor, face_rec)
    enc_matrix = np.array([e["encoding"] for e in employees]) if employees else None


    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  DISPLAY_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, DISPLAY_H)
    cap.set(cv2.CAP_PROP_FPS, 30)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    if not cap.isOpened():
        print("[ERROR] Cannot open camera.")
        return

    print("="*50)
    print("  SYSTEM RUNNING")
    print(f"  Photos folder : {PHOTOS_DIR}/")
    print(f"  Attendance log: {LOG_FILE}")
    print(f"  Tolerance     : {TOLERANCE}")
    print("  [R] Reload  [S] Toggle log  [Q] Quit")
    print("="*50 + "\n")

    frame_idx    = 0
    fps          = 0.0
    fps_t        = time.time()
    fps_cnt      = 0
    show_log     = False
    last_marked  = {}
    face_cache   = []
    flash        = FlashMsg()

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_idx += 1
        fps_cnt   += 1
        elapsed = time.time() - fps_t
        if elapsed >= 1.0:
            fps     = fps_cnt / elapsed
            fps_cnt = 0
            fps_t   = time.time()

        display = frame.copy()


        if frame_idx % FRAME_SKIP == 0 and employees:
            small  = cv2.resize(frame, (0,0), fx=0.5, fy=0.5)
            rgb_sm = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            rects  = detector(rgb_sm, 0)
            face_cache = []

            for rect in rects:
                l = rect.left()   * 2
                t = rect.top()    * 2
                r = rect.right()  * 2
                b = rect.bottom() * 2

                if (r-l) < MIN_FACE_SIZE:
                    continue

                full_rect = dlib.rectangle(l, t, r, b)
                full_rgb  = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                try:
                    shape = predictor(full_rgb, full_rect)
                    enc   = np.array(face_rec.compute_face_descriptor(
                                full_rgb, shape, num_jitters=1))
                except Exception:
                    continue

                emp, dist = identify(enc, employees, enc_matrix)

                if emp:
                    name  = emp["name"]
                    pfile = emp["file"]
                    conf  = max(0, int((1 - dist/TOLERANCE)*100))
                    color = GREEN
                    l1    = f"{name}"
                    l2    = f"Confidence: {conf}%"

                    now_ts = time.time()
                    if now_ts - last_marked.get(name, 0) > COOLDOWN_SEC:
                        direction, ts = mark_log(name, pfile)
                        last_marked[name] = now_ts
                        if direction in ("IN", "OUT"):
                            msg = f"{'✓ CHECKED IN' if direction=='IN' else '✓ CHECKED OUT'}  {name}  @ {ts}"
                            flash.set(msg, GREEN if direction=="IN" else ORANGE)
                            print(f"  [{direction}] {name} @ {ts}")
                        l2 = f"{'✓ IN' if direction=='IN' else ('✓ OUT' if direction=='OUT' else '✓ Logged')} @ {ts}"
                else:
                    name  = "Unknown"
                    conf  = 0
                    color = RED
                    l1    = "Unknown"
                    l2    = f"No match  (dist={dist:.3f})"

                face_cache.append((l, t, r, b, l1, l2, color))

        for (l, t, r, b, l1, l2, color) in face_cache:
            draw_rounded_rect(display, (l,t), (r,b), color, r=10, t=2)
            put_text_bg(display, l1, (l, b+4),  color, 0.58, 1)
            put_text_bg(display, l2, (l, b+26), WHITE, 0.46, 1)

        draw_hud(display, len(employees), fps)
        flash.draw(display)

        if show_log:
            records = get_today_records()
            draw_log_panel(display, records)

        cv2.imshow("AI Attendance System", display)
        key = cv2.waitKey(1) & 0xFF

        if key == ord('q') or key == 27:
            break

        elif key == ord('r'):
            print("\n[Reloading photos folder ...]")
            employees  = load_employees(detector, predictor, face_rec)
            enc_matrix = np.array([e["encoding"] for e in employees]) if employees else None
            face_cache = []
            flash.set(f"Reloaded {len(employees)} employees", CYAN, 2)

        elif key == ord('s'):
            show_log = not show_log

    cap.release()
    cv2.destroyAllWindows()
    print(f"\n[Done] Attendance saved to {LOG_FILE}\n")

def verify_face(employee_id,detector,predictor,face_rec):
    fd=FaceData.get_by_id(employee_id)
    if not fd or not fd.face_encoding:
        print(f"No face encoding found for employee {employee_id}")
        return
    expected_enc=np.array([float(x) for x in fd.face_encoding.split(",")])
    emp =Employee.get_by_id(employee_id)
    print(f"Testing face for: {employee_id}")
    print("press q to quit")
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Unable to open camera.")
        return
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        rgb=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rects =detector.detect(rgb,0)
        for rect in rects:
            l,t,r,b=rect.left(),rect.top(),rect.right(),rect.bottom()
            shape=predictor(rgb,l,t)
            enc=np.array(face_rec.compute_face_descriptor(rgb,shape,num_jitters=1))
            dist=np.linalg.norm(expected_enc-enc)
            match=dist<=TOLERANCE
            color=(0,255,0) if match else(0,0,220)
            label=f"{'Match' if match else 'Not Match'} dist {dist:.3f}"
            cv2.rectangle(frame,(l,t),(r,b),color,2)
            cv2.putText(frame,label,(l,b+22),cv2.FONT_HERSHEY_DUPLEX,0.55,color,1)
        cv2.imshow(f"Verify-{employee_id}", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()

def list_faces():
    records = FaceData.get_all()
    if not records:
        print("\n[No records found]")
        return
    for fd in records:
        emp=Employee.get_by_id(fd.employee_id)
        name=emp.first_name() if emp else "_"
        print(f"{fd.face_id:<5}{fd.employee_id:<8}{fd.image_path or '-':<45}{(fd.created_at or '-'):<20}")
        print(f"Name: {name}")



if __name__ == "__main__":


    parser = argparse.ArgumentParser()
    parser.add_argument("--download-models", action="store_true",
                        help="Download dlib models (run once)")
    args = parser.parse_args()
    if args.download_models:
        download_models()
    else:
        run()