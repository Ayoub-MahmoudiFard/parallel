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

router = APIRouter(prefix="/process/using_a_queue_to_exchange_data", tags=["Using a queue to exchange data"])

output_list = []

### کلاس های سناریو 1
class producer(multiprocessing.Process):
    
    def __init__(self, queue):

        multiprocessing.Process.__init__(self)
        self.queue = queue
        
    def run(self) :
        for i in range(10):
            item = random.randint(0, 256)
            self.queue.put(item)
            log (f"Process Producer : item %d appended to queue %s" % (item,self.name))
            time.sleep(1)
            log (f"The size of queue is %s" % self.queue.qsize())

class consumer(multiprocessing.Process):
    
    def __init__(self, queue):

        multiprocessing.Process.__init__(self)
        self.queue = queue

    def run(self):
        while True:
            ## نکته
            # در این برنامه اگر مصرف کننده زودتر اجرا شود آنگاه
            # چون صف در ابتدا خالی است آنگاه مصرف کننده از حلقه
            if (self.queue.empty()):
                log (f"the queue is empty")
                break
            else :
                time.sleep(2)
                item = self.queue.get()
                log (f'Process Consumer : item %d popped from by %s ' % (item, self.name))
                time.sleep(1)

### کلاس های سناریو 2
class Producer2(multiprocessing.Process):

    def __init__(self, queue):
        super().__init__()
        self.queue = queue

    def run(self):

        for i in range(10):

            item = random.randint(1,100)

            self.queue.put(item)

            log(f"Producer -> {item}")

            time.sleep(1)

        ## پایان تولید
        self.queue.put(None)

        log("Producer پایان یافت.")

class Consumer2(multiprocessing.Process):

    def __init__(self, queue):
        super().__init__()
        self.queue = queue

    def run(self):

        while True:

            item = self.queue.get()

            if item is None:

                log("Consumer سیگنال پایان را دریافت کرد.")

                break

            log(f"Consumer <- {item}")

            time.sleep(2)

        log("Consumer پایان یافت.")

### کلاس های سناریو 3
class Producer3(multiprocessing.Process):

    def __init__(self, queue):
        super().__init__()
        self.queue = queue

    def run(self):

        products = [
            {"id": 1, "name": "Laptop"},
            {"id": 2, "name": "Mouse"},
            {"id": 3, "name": "Keyboard"}
        ]

        for product in products:

            self.queue.put(product)

            log(f"Producer : {product}")

            time.sleep(1)

        # پایان ارسال
        self.queue.put(None)

class Consumer3(multiprocessing.Process):

    def __init__(self, queue):
        super().__init__()
        self.queue = queue

    def run(self):

        while True:

            product = self.queue.get()

            if product is None:
                log("Consumer : پایان دریافت اطلاعات")
                break

            log(
                f"Consumer : Code={product['id']} ، Name={product['name']}"
            )

            time.sleep(1)

@router.get("/{scenario}")
def run_process( scenario: str ):

    output_list.clear()

    start = time.perf_counter()

    # سناریو 1
    if scenario == '1':

        senario_name = "استفاده از صف برای تبادل داده"
        html_file_name = "using_a_queue_to_exchange_data_1.html"

        queue = multiprocessing.Queue()

        process_producer = producer(queue)
        process_consumer = consumer(queue)

        process_producer.start()
        process_consumer.start()

        process_producer.join()
        process_consumer.join()

    # سناریو 2
    # پایان مصرف‌کننده با Sentinel Value
    # نشان دادن روش استاندارد پایان دادن به Consumer.
    # پس از اتمام کار یک مقدار ویژه (Sentinel) داخل صف قرار می‌دهد.
    elif scenario == "2":

        senario_name = "پایان Consumer با Sentinel"

        html_file_name = "using_a_queue_to_exchange_data_2.html"

        queue = multiprocessing.Queue()

        p = Producer2(queue)

        c = Consumer2(queue)

        p.start()
        c.start()

        p.join()
        c.join()

    # سناریو 3
    # چند Producer و یک Consumer
    # نشان دادن اینکه چند پردازش می‌توانند هم‌زمان در یک 
    # صف مشترک داده قرار دهند.
    elif scenario == "3":

        senario_name = "ارسال چند نوع داده از طریق Queue"

        html_file_name = "using_a_queue_to_exchange_data_1.html"

        queue = multiprocessing.Queue()

        p = Producer3(queue)
        c = Consumer3(queue)

        p.start()
        c.start()

        p.join()
        c.join()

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