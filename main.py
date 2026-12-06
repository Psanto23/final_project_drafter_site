from drafter import *
from dataclasses import dataclass
from datetime import date



@dataclass
class Event:
    name:str
    day: str
    start_time: str
    duration: float
    
@dataclass
class State:
    schedule: list[Event]
    start_time:int
    end_time:int
    start_date:str
    start_day: int
    r:int
    g:int
    b:int
    style: str
    increment:float
    error:str
    


DAYS = ["Sun","Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun",
        "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]

HOURS = ["12:00 am", "1:00 am", "2:00 am", "3:00 am", "4:00 am", "5:00 am",
 "6:00 am", "7:00 am", "8:00 am", "9:00 am", "10:00 am", "11:00 am",
 "12:00 pm", "1:00 pm", "2:00 pm", "3:00 pm", "4:00 pm", "5:00 pm",
 "6:00 pm", "7:00 pm", "8:00 pm", "9:00 pm", "10:00 pm", "11:00 pm"]
@route
def index(state:State)->Page:
    '''
    this is the main page of the site where
    you can see and make your schedule and
    access all the other pages
    '''
    #css
    set_website_style(state.style)
    add_website_css(
    "table",
    f"background-color: rgb({state.r}, {state.g}, {state.b});")
    #creation of table
    rows = []
    hours = make_hours(state)
    for time in hours:
        rows.append([time] + [" "] * 7)
    #where events are added
    week = DAYS[state.start_day:state.start_day + 7]
    for event in state.schedule:
        if event.start_time not in hours or event.day not in week:
            continue                                  # skip events outside the current view
        x = hours.index(event.start_time)             # row of the start time
        y = week.index(event.day) + 1                 # +1 skips the time column
        slots = round(event.duration / state.increment)
        for i in range(slots):
            if x + i < len(rows):
                rows[x + i][y] = event.name
        
    return Page(state, [
        Text(state.error),
        Header("Schedulizer", ),
        "Starting Week: ",
        DateInput("day", state.start_date),
        Button("Go", "change_date"),
        "\n",
        Button("Add Event+", "event_form"),
        Button("Remove Event-", "remove_form"),
        Button("Customize", "customize_form"),
        Button("Settings", "schedule_settings"),
        Table(rows, ["Time"] + DAYS[state.start_day:state.start_day+7]),
        ])

@route
def change_date(state: State, day: str)-> Page:
    '''
    Updates the date and moves the week to the
    correct day accordingly
    '''
    state.start_day = convert_date_to_num(day)
    state.start_date = day
    return index(state)


#adds event
@route
def event_form(state: State)-> Page:
    '''
    A page that allows the user
    to customize their event
    '''
    days = make_week(state.start_day)
    day_times = make_hours(state)
    
    return Page(state, [

        Header("New Event"),
        "\n",
        Text(state.error),
        "\n"
        "Event title:",
        TextBox("name"),
        "\n",
        "Day: ",
        SelectBox("day", days),
        "\n Start Time: ",
        SelectBox("start",day_times),
        "\n"
        "Duration:",
        TextBox("duration", "1.0"),
        Button("Add Event", "add_event"),
        Button("Back","index")
        
        ])

#actually adds an event and catches errors
@route
def add_event(state: State,name:str,day:str,start:str,duration:str)->Page:
    '''
    The updating of the schedule
    to add the event
    '''
    if(name == ""):
        state.error = "error_NO_NAME_GIVEN"
        return event_form(state)
    try:
        float(duration)
    except ValueError:
        state.error ="error_INCORRECT_DURATION_FORMAT"
        return event_form(state)
    event = Event(name, day, start, float(duration))
    state.schedule.append(event)
    state.error = ""
    return index(state)


@route
def remove_form(state:State)->Page:
    '''
    Page that allows the user to
    remove a chosen event
    '''
    if(state.schedule == []):
        state.error = "No events to remove!"
        return index(state)
    #list of scheduled events
    drop_down = []
    for event in state.schedule:
        drop_down.append(event.name)
    return Page(state, [
        "Select the event you want to remove:",
        SelectBox("remove",drop_down),
        Button("Done", "remove_event"),
        Button("Back","index")

        
        ])
@route
def remove_event(state:State,remove:str)->Page:
    '''
    Updates the state to remove the event, this was a special form
    of the for loop that AI showed me
    '''
    state.schedule = [event for event in state.schedule if event.name != remove]
    return index(state)
@route
def schedule_settings(state:State)->Page:
    '''
    Allows user to change the times increment
    of the schedule
    '''
    return Page(state, [
        Text(state.error),
        "Pick Start of Day",
        SelectBox("start", HOURS),
        "Pick End of Day",
        SelectBox("end", HOURS),
        "\nEnter a float for day increment",
        TextBox("inc", "1.0"),
        Button("Confirm Changes","enact_settings"),
        Button("Back","index")
                        ])
    
@route
def customize_form(state:State)->Page:
    '''
    Allows the user to choose a custom time range
    and color for schedule
    '''
    return Page(state, [
        Text(state.error),
        "\n",
        "Site Style",
        SelectBox("style", ["sakura","terminal","brutal","retro",
                            "skeleton","98","xp","7","tacit",
                            "almond","daub","latex","pico",
                            "none"],state.style),
        "\nTable Color (enter a value 0-255 for each)",
        "\nRed",
        #TextBox (varName, initialValue)
        TextBox("r", "255"),
        "\nGreen",
        TextBox("g", "255"),
        "\nBlue",
        TextBox("b", "255"),
        "\n",
        Button("Confirm Changes","enact_customs"),
        Button("Back","index")
        ])
    
@route
def enact_customs(state:State,r:str,g:str,b:str,style:str)->Page:
    '''
    Updates the states to the users customizations
    '''
    state.r = r
    state.g = g
    state.b = b
    state.style = style
    state.error = ""
    return index(state)

@route
def enact_settings(state:State, start:str, end:str,inc:str)->Page:
    if(start == end or label_to_num(start) > label_to_num(end)):
        state.error = "error_INCORRECT_TIMEFRAME"
        return schedule_settings(state)
    state.start_time = label_to_num(start)
    state.end_time = label_to_num(end)
    try:
        state.increment = float(inc)
        state.error = ""
        return index(state)
    except ValueError:
        state.error = "error_NO_FLOAT_INPUTTED"
        return schedule_settings(state)
    
#helper functions
def convert_date_to_num(date:str):
    date = date.split("-")
    year = date[0]
    year = int(year[2:])
    day = int(date[2])
    month = int(date[1])
    #the math formula: (year + year/4 + day - 1 (if leap year or Jan or Feb) + month constant) mod 7
    y = year//4
    if(year/4 == 0):
        y = y-1
    y = y+day+year
    print(y)
    if(month == 1 or month == 10):
        y = y+6
    if(month == 2 or month == 3 or month == 11):
        y = y+2
    if(month == 4 or month == 7):
        y = y+5
    if(month == 6):
        y = y+3
    if(month == 8):
        y = y+1
    if(month == 9 or month == 12):
        y = y+4

    return y%7

def convert_time_to_num(time:str)->int:
    if(time == ""):
        return 0
    times = time.split(":")
    hours = int(times[0])
    split = times[1]
    minutes = int(split[0:2])
    am_pm = split[2:]
    if(hours == 12):
        hours = 0
    if(am_pm == "PM"):
        hours = hours + 12 
    
    return hours*100 + minutes
    
def convert_day(day:str)->int:
    if(day == "Sun"):
        return 1
    if(day == "Mon"):
        return 2
    if(day == "Tue"):
        return 3
    if(day == "Wed"):
        return 4
    if(day == "Thu"):
        return 5
    if(day == "Fri"):
        return 6
    if(day == "Sat"):
        return 7
    
def time_label(num: float)->str:
    total = round(num * 60)
    hours, mins = divmod(total,60)
    hours = hours%24
    suffix = "am" if hours < 12 else "pm"
    hour12 = hours % 12 or 12
    return f"{hour12}:{mins:02d} {suffix}"

def label_to_num(label: str) -> int:
    clock, suffix = label.split(" ")     
    h, m = clock.split(":")              
    hours = int(h) % 12                 
    if suffix == "pm":
        hours += 12
    return hours

def make_hours(state: State) -> list[str]:
    count = round((state.end_time - state.start_time) / state.increment) + 1
    return [time_label(state.start_time + i * state.increment) for i in range(count)]
def make_week(day:int)->list[str]:
    if(day == 0):
        return (["Sun","Mon","Tue","Wed","Thu","Fri","Sat"])
    if(day == 1):
        return (["Mon","Tue","Wed","Thu","Fri","Sat","Sun"])
    if(day == 2):
        return (["Tue","Wed","Thu","Fri","Sat","Sun","Mon"])
    if(day == 3):
        return (["Wed","Thu","Fri","Sat","Sun","Mon","Tue"])
    if(day == 4):
        return (["Thu","Fri","Sat","Sun","Mon","Tue","Wed"])
    if(day == 5):
        return (["Fri","Sat","Sun","Mon","Tue","Wed","Thu"])
    return (["Sat","Sun","Mon","Tue","Wed","Thu","Fri"])

        
start_server(State([],6,22,date.today().isoformat(),0,255,255,255,"sakura",1.0,""))
