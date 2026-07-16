import multiprocessing

import time
import random

from fastapi import APIRouter
from pathlib import Path
from fastapi.responses import HTMLResponse

# لاگ سیستم #
import sys
import arabic_reshaper
from bidi.algorithm import get_display

sys.stdout.reconfigure(encoding='utf-8')

import logging

def fix_persian(text: str):
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

def log(message, level="info"):
    output_list.append(message)

    message = fix_persian(message)

    if level == "error":
        logger.error(message)
    elif level == "warning":
        logger.warning(message)
    else:
        logger.info(message)
        
# پایان لاگ سیستم #

router = APIRouter(prefix="/process/defining_processes_in_a_subclass", tags=["Defining processes in a subclass"])

output_list = []

### کلاس سناریو 1
class MyProcess(multiprocessing.Process):
    def run(self):
        log (f'called run method by %s' %self.name)
        return

### کلاس سناریو 2
class SquareProcess(multiprocessing.Process):

    def __init__(self, number):
        super().__init__()
        self.number = number

    def run(self):

        log(f"{self.name} : {self.number}² = {self.number ** 2}")

        time.sleep(1)

### کلاس سناریو 3
class FileProcess(multiprocessing.Process):

    def __init__(self, filename):

        super().__init__()

        self.filename = filename

    def load(self):

        log(f"{self.name} فایل {self.filename} را بارگذاری کرد.")
        time.sleep(1)

    def process(self):

        log(f"{self.name} فایل {self.filename} پردازش شد.")
        time.sleep(1)

    def save(self):

        log(f"{self.name} {self.filename} ذخیره شد.")
        time.sleep(1)

    def run(self):

        self.load()
        self.process()
        self.save()

        log(f"{self.name} فایل {self.filename} پایان یافت.")

@router.get("/{scenario}")
def run_process( scenario: str ):

    output_list.clear()

    start = time.perf_counter()

    # سناریو 1
    if scenario == '1':
        senario_name = "تعریف فرآیندها در یک زیرکلاس"
        html_file_name = "defining_processes_in_a_subclass_1.html"

        for i in range(10):
            process = MyProcess()
            process.start()
            process.join()
    
    # سناریو 2
    # ارسال داده به Process از طریق Constructor
    elif scenario == "2":

        senario_name = "ارسال داده به Process با استفاده از Constructor"
        html_file_name = "defining_processes_in_a_subclass_2.html"

        processes = []

        for i in range(1,6):
            p = SquareProcess(i)
            processes.append(p)
            p.start()

        for p in processes:
            p.join()

    # سناریو 3
    # Process با چند متد داخلی (Object-Oriented Process)
    # در پروژه‌های واقعی معمولاً کل منطق داخل run() نوشته نمی‌شود.
    # استفاده از run() به عنوان  هماهنگ‌ کننده.
    elif scenario == "3":

        senario_name = "طراحی شی‌گرا برای Process"

        html_file_name = "defining_processes_in_a_subclass_1.html"

        files = [
            "report.pdf",
            "users.csv",
            "sales.xlsx"
        ]

        processes = []

        for file in files:

            p = FileProcess(file)
            processes.append(p)
            p.start()

        for p in processes:

            p.join()


    end = time.perf_counter()

    current_file_path = Path(__file__).resolve()
    with open(current_file_path.parent.parent.parent /"templates"/"reports_process"/ html_file_name, "r", encoding="utf-8") as f:
        html_content = f.read()

    return {
        "senario_name": senario_name,
        "execution_time": end - start,
        "output": output_list,
        "document": HTMLResponse(content=html_content)
    }