from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .routers import home
from .routers import methods


# Thread
from .routers.thread import defining_a_thread
from .routers.thread import determining_the_current_thread
from .routers.thread import defining_a_thread_subclass
from .routers.thread import thread_synchronization_with_a_lock
from .routers.thread import thread_synchronization_with_rlock
from .routers.thread import thread_synchronization_with_semaphores
from .routers.thread import thread_synchronization_with_a_condition
from .routers.thread import thread_synchronization_with_event
from .routers.thread import thread_synchronization_with_a_barrier
from .routers.thread import thread_synchronization_with_queue


# Process
from .routers.process import spawning_a_process
from .routers.process import naming_a_process
from .routers.process import running_processes_in_the_background
from .routers.process import killing_a_process
from .routers.process import defining_processes_in_a_subclass
from .routers.process import using_a_queue_to_exchange_data
from .routers.process import synchronizing_processes
from .routers.process import using_a_process_pool


BASE_DIR = Path(__file__).resolve().parent

app = FastAPI()

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.state.templates = Jinja2Templates(directory=BASE_DIR / "templates")

app.include_router(home.router)
app.include_router(methods.router)

# Thread
app.include_router(defining_a_thread.router)
app.include_router(determining_the_current_thread.router)
app.include_router(defining_a_thread_subclass.router)
app.include_router(thread_synchronization_with_a_lock.router)
app.include_router(thread_synchronization_with_rlock.router)
app.include_router(thread_synchronization_with_semaphores.router)
app.include_router(thread_synchronization_with_a_condition.router)
app.include_router(thread_synchronization_with_event.router)
app.include_router(thread_synchronization_with_a_barrier.router)
app.include_router(thread_synchronization_with_queue.router)


# Process
app.include_router(spawning_a_process.router)
app.include_router(naming_a_process.router)
app.include_router(running_processes_in_the_background.router)
app.include_router(killing_a_process.router)
app.include_router(defining_processes_in_a_subclass.router)
app.include_router(using_a_queue_to_exchange_data.router)
app.include_router(synchronizing_processes.router)
app.include_router(using_a_process_pool.router)


