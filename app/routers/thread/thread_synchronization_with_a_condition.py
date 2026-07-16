import threading
import time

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


router = APIRouter(prefix="/thread/thread_synchronization_with_a_condition", tags=["Thread synchronization with a condition"])

output_list = []

items = []
condition = threading.Condition()

def now_time():
    return datetime.now().strftime("%H:%M:%S")

class Consumer(threading.Thread):
    def __init__(self, name, empty_message, consume_message, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.name = name
        self.empty_message = empty_message
        self.consume_message = consume_message

    def consume(self):
        ## check condition
        with condition:
            
            # مصرف کننده زمانی می تواند بخواند که بافر خالی نباشد
            if len(items) == 0:
                #output_list.append(f'[{now_time()}]: <b>{self.name}</b>: <b style="color: red;">{self.empty_message}</b>')
                log(f'[{now_time()}]: {self.name}: {self.empty_message}')
                
                ## wait for signal
                condition.wait()

            items.pop()
            #output_list.append(f'[{now_time()}]: <b>{self.name}</b>: {self.consume_message}')
            log(f'[{now_time()}]: {self.name}: {self.consume_message}')
            
            ## send signal
            condition.notify()

    def run(self):
        for i in range(20):
            time.sleep(2)
            self.consume()

class Producer(threading.Thread):
    def __init__(self, name, full_message, produce_message, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.name = name
        self.full_message = full_message
        self.produce_message = produce_message
    
    def produce(self):
        with condition:
            
            # تولید کننده زمانی می تواند بخواند که بافر پر نباشد
            if len(items) == 10:
                #output_list.append(f'[{now_time()}]: <b>{self.name}</b>: <b style="color: red;">{self.full_message}<b>')
                log(f'[{now_time()}]: {self.name}: {self.full_message}')
                
                ## signal
                condition.wait()

            items.append(1)
            #output_list.append(f'[{now_time()}]: <b>{self.name}</b>: {self.produce_message} {len(items)}')
            log(f'[{now_time()}]: {self.name}: {self.produce_message} {len(items)}')

            ## send signal
            condition.notify()

    def run(self):
        for i in range(20):
            time.sleep(0.5)
            self.produce()


@router.get("/{scenario}")
def run_threads( scenario: str ):

    senario_name = ''
    html_file_name = ''
    start = time.perf_counter()
    output_list.clear()

    # خط تولید محصول با دو بازوی رباتیک و شروع ربات دوم قبل از داشتن محصول
    if scenario == '1':
        senario_name = "همگام‌سازی نخ‌ها با یک شرط"
        html_file_name = "thread_synchronization_with_a_condition_1.html"

        t1 = Producer(
            name="ربات تولید",
            full_message="نوار نقاله پر است. توقف تولید",
            produce_message='یک محصول به نوار نقاله اضافه شد تعداد کل:'
        )

        t2 = Consumer(
            name="ربات بسته بندی",
            empty_message="محصولی برای بسته بندی در نوار نقاله وجود ندارد",
            consume_message='یک محصول از نوار نقاله برداشته و بسته بندی شد'
        )

        t1.start()
        t2.start()
        t1.join()
        t2.join()

    # سیستم مدیریت آپلود و پردازش تصویر در یک شبکه اجتماعی
    if scenario == '2':
        senario_name = "همگام‌سازی نخ‌ها با یک شرط"
        html_file_name = "thread_synchronization_with_a_condition_2.html"

        t1 = Producer(
            name="برنامه آپلودر",
            full_message="ظرفیت موقت پر است توقف آپلود ...",
            produce_message='یک تصویر جدیدآپلود شد تعداد کل:'
        )

        t2 = Consumer(
            name="برنامه پردازشگر",
            empty_message="صفی خالی است. منتظر آپلود جدید",
            consume_message='یک تصویر جدید پردازش و ذخیره شد'
        )

        t1.start()
        t2.start()
        t1.join()
        t2.join()

    # سیستم مدیریت سفارشات یک رستوران آنلاین (مثل اسنپ‌ فود)
    if scenario == '3':
        senario_name = "همگام‌سازی نخ‌ها با یک شرط"
        html_file_name = "thread_synchronization_with_a_condition_3.html"

        t1 = Producer(
            name="اپلیکیشن سفارش‌ گیری",
            full_message="آشپزخانه شلوغ است! ثبت سفارش موقتاً متوقف شد...",
            produce_message='سفارش جدید دریافت و به آشپزخانه ارسال شد.'
        )

        t2 = Consumer(
            name="سرآشپز حمید",
            empty_message="فعلاً سفارشی نیست، استراحت می‌کنم...",
            consume_message='یک سفارش آماده شد و تحویل پیک گردید'
        )

        t1.start()
        t2.start()
        t1.join()
        t2.join()    
    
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