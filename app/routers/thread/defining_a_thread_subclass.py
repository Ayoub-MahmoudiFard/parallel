import time
import os
from random import randint
from threading import Thread

from fastapi import APIRouter
from pathlib import Path
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/thread/defining_a_thread_subclass", tags=["Defining a thread subclass"])

output_list = []

class MyThreadClass (Thread):
    def __init__(self, name, duration):
        Thread.__init__(self)
        self.name = name
        self.duration = duration

    def run(self):
        output_list.append ("---> <b style=\"color: red;\">" + self.name + "</b> درحال پخت, توسط process ID " + str(os.getpid()) + "\n")
        time.sleep(self.duration)
        output_list.append ("---> <b style=\"color: green;\">" + self.name + "</b> آماده است.\n")

@router.get("/{scenario}")
def run_threads( scenario: str ):

    output_list.clear()

    senario_name = ''
    html_file_name = ''
    start = time.perf_counter()

    # Thread Creation
    thread1 = MyThreadClass("پیتزا ", randint(1,2))
    thread2 = MyThreadClass("برگر ", randint(1,2))
    thread3 = MyThreadClass("برگر ", randint(1,2))
    thread4 = MyThreadClass("سالاد ", randint(1,2))
    thread5 = MyThreadClass("سوپ ", randint(1,2))
    thread6 = MyThreadClass("استیک ", randint(1,2))
    thread7 = MyThreadClass("ساندویچ ", randint(1,2))
    thread8 = MyThreadClass("لازانیا ", randint(1,2))
    thread9 = MyThreadClass("املت ", randint(1,2))

    ## آشپزی با چند آشپز به صورت همزمان
    if scenario == '1':

        senario_name = "تعریف کلاس همزمانی"
        html_file_name = "defining_a_thread_subclass_1.html"

        # Thread Running
        thread1.start()
        thread2.start()
        thread3.start()
        thread4.start()
        thread5.start()
        thread6.start()
        thread7.start()
        thread8.start()
        thread9.start()

        # Thread joining
        thread1.join()
        thread2.join()
        thread3.join()
        thread4.join()
        thread5.join()
        thread6.join()
        thread7.join()
        thread8.join()
        thread9.join()

    ## آشپزی با چند آشپز به صورت همزمان
    elif scenario == '2':

        senario_name = "تعریف کلاس متوالی"
        html_file_name = "defining_a_thread_subclass_2.html"

        thread1.start()
        thread1.join()

        thread2.start()
        thread2.join()

        thread3.start()
        thread3.join()

        thread4.start()
        thread4.join()

        thread5.start()
        thread5.join()

        thread6.start()
        thread6.join()

        thread7.start()
        thread7.join()

        thread8.start()
        thread8.join()

        thread9.start()
        thread9.join()

    ## آشپزی سه نوع غذا صبحانه و نهار و شام به صورت متوالی و موازی 
    elif scenario == '3':

        senario_name = "تعریف کلاس همزمانی و بخش بندی شده"
        html_file_name = "defining_a_thread_subclass_3.html"

        output_list.append("-------------صبحانه-----------")

        # Thread Running
        thread1.start()
        thread2.start()
        thread3.start()
        thread1.join()
        thread2.join()
        thread3.join()

        output_list.append("-------------نهار-----------")

        thread4.start()
        thread5.start()
        thread6.start()
        thread4.join()
        thread5.join()
        thread6.join()

        output_list.append("------------شام------------")

        thread7.start()
        thread8.start()
        thread9.start()
        thread7.join()
        thread8.join()
        thread9.join()
        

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