from fastapi import APIRouter, HTTPException

router = APIRouter(prefix='/methods', tags=["Methods"])

@router.get('/{selected_method}')
def get_tools(selected_method: str):

    if selected_method == 'thread':
        return [
            {"id": 'defining_a_thread', "name": "Defining a thread"},
            {"id": 'determining_the_current_thread', "name": "Determining the current thread"},
            {"id": 'defining_a_thread_subclass', "name": "Defining a thread subclass"},
            {"id": 'thread_synchronization_with_a_lock', "name": "Thread synchronization with a lock"},
            {"id": 'thread_synchronization_with_rlock', "name": "Thread synchronization with RLock"},
            {"id": 'thread_synchronization_with_semaphores', "name": "Thread synchronization with semaphores"},
            {"id": 'thread_synchronization_with_a_condition', "name": "Thread synchronization with a condition"},
            {"id": 'thread_synchronization_with_event', "name": "Thread synchronization with event"},
            {"id": 'thread_synchronization_with_queue', "name": "Thread synchronization with queue"},
            {"id": 'thread_synchronization_with_a_barrier', "name": "Thread synchronization with a barrier"}
        ]
    elif selected_method == 'process':
        return [
            {"id": 'spawning_a_process', "name": "Spawning a process"},
            {"id": 'naming_a_process', "name": "Naming a process"},
            {"id": 'running_processes_in_the_background', "name": "Running processes in the background"},
            {"id": 'killing_a_process', "name": "Killing a process"},
            {"id": 'defining_processes_in_a_subclass', "name": "Defining processes in a subclass"},
            {"id": 'using_a_queue_to_exchange_data', "name": "Using a queue to exchange data"},
            {"id": 'synchronizing_processes', "name": "Synchronizing processes"},
            {"id": 'using_a_process_pool', "name": "Using a process pool"}
        ]