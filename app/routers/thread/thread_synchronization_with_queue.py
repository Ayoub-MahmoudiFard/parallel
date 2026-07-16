from random import randrange
from queue import Queue

from threading import Barrier, Thread
from time import ctime, sleep

import time
import random

from datetime import datetime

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

router = APIRouter(prefix="/thread/thread_synchronization_with_queue", tags=["Thread synchronization with queue"])

output_list = []

### کلاس های سناریو اول
class Producer(Thread):
    def __init__(self, queue):
        Thread.__init__(self)
        self.queue = queue
        
    def run(self):
        for i in range(5):
            item = random.randint(0, 256)
            self.queue.put(item)
            
            log (f'Producer notify : item N° {item} appended to queue by {self.name}')
            time.sleep(1)

class Consumer(Thread):
    def __init__(self, queue):
        Thread.__init__(self)
        self.queue = queue
    
    def run(self):
        while True:
            item = self.queue.get()
            log (f'Consumer notify : {item} popped from queue by {self.name}')
            #هر بار که یک آیتم پردازش می‌شود، باید فراخوانی شود
            self.queue.task_done()

### کلاس های سناریو دوم
class Producer2(Thread):

    def __init__(self, queue):
        super().__init__()
        self.queue = queue

    def run(self):

        for i in range(10):

            item = random.randint(1,100)

            self.queue.put(item)

            log(f"Producer آیتم {item} را وارد صف کرد.")

            time.sleep(0.3)

class Consumer2(Thread):

    def __init__(self, queue):
        super().__init__()

        self.queue = queue

    def run(self):

        while True:

            item = self.queue.get()

            log(f"Consumer در حال پردازش {item}")

            time.sleep(2)

            self.queue.task_done()    

### کلاس های سناریو سوم
class Sender(Thread):

    def __init__(self, queue):
        super().__init__()
        self.queue = queue

    def run(self):

        messages = [
            "سلام",
            "وضعیت سیستم",
            "پردازش انجام شد",
            "گزارش ارسال شد",
            "پایان"
        ]

        for msg in messages:

            self.queue.put(msg)

            log(f"Sender : {msg}")

            time.sleep(1)

class Receiver(Thread):

    def __init__(self, queue):
        super().__init__()
        self.queue = queue

    def run(self):

        for _ in range(5):

            message = self.queue.get()

            log(f"Receiver : {message}")

            self.queue.task_done()


@router.get("/{scenario}")
def run_threads( scenario: str ):

    senario_name = ''
    html_file_name = ''
    start = time.perf_counter()
    output_list.clear()

    # سناریو 1
    if scenario == '1':

        senario_name = "ارتباط نخ‌ها با استفاده از صف"
        html_file_name = "thread_synchronization_with_queue_1.html"

        queue = Queue()
        t1 = Producer(queue)

        t2 = Consumer(queue)
        t3 = Consumer(queue)
        t4 = Consumer(queue)

        t1.start()
        t2.start()
        t3.start()
        t4.start()

        t1.join()
        t2.join()
        t3.join()
        t4.join()

    # سناریو دوم
    # صف با اندازه محدود (Bounded Queue)
    # اگر تولید کننده سریع‌تر از مصرف کننده تولید کند، متد افزایش بلوک می‌شود تا جا در صف باز شود.
    elif scenario == "2":

        senario_name = "صف با ظرفیت محدود"

        html_file_name = "thread_synchronization_with_queue_1.html"

        ### صف محدود
        queue = Queue(maxsize=3)

        p = Producer2(queue)

        c = Consumer2(queue)

        c.daemon = True

        p.start()
        c.start()

        p.join()

        # این دستور برنامه را متوقف نگه می‌دارد تا
        # تمام آیتم‌هایی که در صف قرار داده شده‌اند، توسط مصرف‌کننده (مصرف کننده) پردازش شوند.
        queue.join()

    # سناریو سوم
    # انتقال پیام بین دو Thread
    # صف فقط برای اعداد یا محصولات نیست،
    # بلکه برای انتقال هر نوع داده بین نخ ها استفاده می‌شود.
    elif scenario == "3":

        senario_name = "انتقال پیام بین Threadها"

        html_file_name = "thread_synchronization_with_queue_1.html"

        queue = Queue()

        sender = Sender(queue)
        receiver = Receiver(queue)

        sender.start()
        receiver.start()

        sender.join()
        
        # این دستور برنامه را متوقف نگه می‌دارد تا
        # تمام آیتم‌هایی که در صف قرار داده شده‌اند، توسط مصرف‌کننده (مصرف کننده) پردازش شوند.
        queue.join()

        receiver.join()

    end = time.perf_counter()

    current_file_path = Path(__file__).resolve()
    with open(current_file_path.parent.parent.parent /"templates"/"reports_thread"/ html_file_name, "r", encoding="utf-8") as f:
        html_content = f.read()

    return {
        "senario_name": senario_name,
        "execution_time": end - start,
        "output": output_list,
        "document": HTMLResponse(content=html_content)
    }