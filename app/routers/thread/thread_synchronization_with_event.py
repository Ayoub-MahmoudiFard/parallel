import threading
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

router = APIRouter(prefix="/thread/thread_synchronization_with_event", tags=["Thread synchronization with event"])

output_list = []
items = []

##
event = threading.Event()

stop_event = threading.Event()
init_event = threading.Event()

def now_time():
    return datetime.now().strftime("%H:%M:%S")

class Consumer(threading.Thread):
    def __init__(self, name, consume_message, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.name = name
        self.consume_message = consume_message

    def run(self):
        for i in range(5):
            # منتظر می‌ماند تا رویداد ست شود
            event.wait()
            
            # وقتی بیدار شد، عملیات را انجام می‌دهد
            time.sleep(1) 
            if items:
                item = items.pop(0) # برداشتن از ابتدای لیست
                output_list.append(f'[{now_time()}]: {self.name}: محصول با کد:{item} {self.consume_message}')
            
class Producer(threading.Thread):
    def __init__(self, name, produce_message, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.name = name
        self.produce_message = produce_message

    def run(self):
        for i in range(5):
            
            time.sleep(1.5) # کمی فاصله برای شبیه‌سازی تولید
            item = random.randint(0, 100)
            items.append(item)
            log (f'[{now_time()}]: {self.name}: محصول با کد:{item} {self.produce_message}')

            # اعلام به مصرف‌کننده که آیتم آماده است
            event.set()
            
            # رویداد را پاک می‌کند تا برای مرحله بعد منتظر بماند
            event.clear()


### کلاس های سناری 2
class Producer2(threading.Thread):

    def run(self):

        while not stop_event.is_set():

            item = random.randint(0,100)

            items.append(item)

            log(f"[{now_time()}] تولید شد : {item}")

            time.sleep(1)

        log("Producer متوقف شد.")

class Consumer2(threading.Thread):

    def run(self):

        while not stop_event.is_set():

            if items:

                item = items.pop(0)

                log(f"[{now_time()}] مصرف شد : {item}")

            time.sleep(0.5)

        log("Consumer متوقف شد.")


### کلاس سناریو 3
class Worker(threading.Thread):

    def __init__(self, name):
        super().__init__()
        self.name = name

    def run(self):

        log(f"{self.name} منتظر فرمان شروع است.")

        init_event.wait()

        log(f"{self.name} شروع به کار کرد.")

        for i in range(3):

            time.sleep(random.randint(1,2))

            log(f"{self.name} مرحله {i+1}")

        log(f"{self.name} پایان یافت.")


@router.get("/{scenario}")
def run_threads(scenario: str):
    output_list.clear()
    items.clear()
    event.clear()
    
    start = time.perf_counter()

    # سناریو اول
    if scenario == '1':

        senario_name = "همگام‌سازی نخ با یک رویداد"
        html_file_name = "thread_synchronization_with_event_1.html"

        t1 = Producer(
            name="ربات تولید",
            produce_message='به نوار نقاله اضافه شد<'
        )

        t2 = Consumer(
            name="ربات بسته بندی",
            consume_message='از نوار نقاله برداشته و بسته بندی شد'
        )

        t1.start()
        t2.start()
        
        t1.join()
        t2.join()

    # سناریو دوم
    # توقف همه Threadها با Event (Shutdown Signal)
    elif scenario == "2":

        senario_name = "توقف Threadها با Event"

        html_file_name = "thread_synchronization_with_event_2.html"

        ###
        stop_event.clear()

        p = Producer2()

        c1 = Consumer2()

        c2 = Consumer2()

        p.start()
        c1.start()
        c2.start()
        
        time.sleep(8)

        log("درخواست توقف صادر شد")

        ###
        stop_event.set()

        p.join()
        c1.join()
        c2.join()

    # سناریو سوم
    #شروع همزمان چند Thread
    elif scenario == "3":

        senario_name = "شروع همزمان Threadها"

        html_file_name = "thread_synchronization_with_event_3.html"

        ###
        init_event.clear()

        workers = []

        for i in range(5):

            w = Worker(f"Worker-{i+1}")

            workers.append(w)

            w.start()

        time.sleep(5)

        log("فرمان شروع صادر شد.")

        ###
        init_event.set()

        for w in workers:

            w.join()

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
