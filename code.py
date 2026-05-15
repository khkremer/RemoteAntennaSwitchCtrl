"""Antenna Switch that reads commands from USB and from a button"""
import time
import board
import digitalio
import usb_cdc
import json
from adafruit_debouncer import Debouncer


state = 0   # this can be 0, a, s or q

MAX_OUTPUTS = 3 # The maximum number of outputs available
selectedAntenna = -1
newSelection = -1
serial = usb_cdc.data
currentValue = 0
currentAntenna = -1
currentState = -1

print("Antenna switch is online")

def turnAllRelaysOff() :
    global selectedAntenna
    global ant1, ant2, ant3, led
    currentSelection = -1
    ant1.value = False
    ant2.value = False
    ant3.value = False
    led.value = False

def selectAntenna(ant, val) :
    global selectedAntenna
    print("Select antenna ", ant)
    # print("selectedAntenna ", selectedAntenna);
    if (selectedAntenna == ant and val == True) :
        return

    turnAllRelaysOff()
    selectedAntenna = -1
    if (val == False) :
        return

    if (ant == 1) :
        ant1.value = True
    elif (ant == 2) :
        ant2.value = True
    elif (ant == 3) :
        ant3.value = True
    else :
        print("ERROR: Invalid selection: ", ant)
    selectedAntenna = ant

def handlePreviousState() :
    global currentValue
    global state
    global currentAntenna, currentState, newSelection
    print("handlePreviousState", state)
    if (state == 's') :
        print("Found 'S'", currentValue)
        selectAntenna(newSelection, currentValue)
    elif (state == 'a') :
        print("Found 'A'", currentValue)
        setAntenna(currentValue)
    elif (state == 'q') :
        print("Found 'Q'")
        queryAntennas()
    currentValue = 0
    currentState = 0

def queryAntennas() :
    global serial
    global ant1, ant2, ant3
    ants = {
        "ant1" : ant1.value,
        "ant2" : ant2.value,
        "ant3" : ant3.value
    }

    json.dump(ants, serial)

def setAntenna(newValue) :
    global newSelection
    print("setAntenna", newValue)
    newSelection = newValue

def proccessIncomingByte(c) :
    global currentValue
    global state
    print("in processIncomingByte - found", c)
    if (c.isdigit()) :
        print("Found a digit", c)
        currentValue = currentValue * 10
        currentValue = currentValue + ord(c) - ord('0')
    else :
        print("Found a non-digit", c)
        # the end of the numnber signals a state change
        handlePreviousState()

        # set the new state, if we recognize it
        c = c.decode("utf-8").lower()
        if (c == 's') :
            state = 's'
        elif (c == 'a') :
            state = 'a'
        elif (c == 'q') :
            state = 'q'
        else :
            print("Cannot determine input",c)
            state = 0
        print("setting state to", state)




led = digitalio.DigitalInOut(board.LED)
led.direction = digitalio.Direction.OUTPUT

ant1 = digitalio.DigitalInOut(board.GP11)
ant1.direction = digitalio.Direction.OUTPUT

ant2 = digitalio.DigitalInOut(board.GP13)
ant2.direction = digitalio.Direction.OUTPUT

ant3 = digitalio.DigitalInOut(board.GP14)
ant3.direction = digitalio.Direction.OUTPUT

button_raw = digitalio.DigitalInOut(board.GP16)
button_raw.switch_to_input(pull=digitalio.Pull.DOWN)
button = Debouncer(button_raw)

currentSelection = -1

turnAllRelaysOff()

# Set the default
ant1.value = True

cnt = 0

while True:
    button.update()
    if serial.in_waiting > 0 :
        print("serial.in_waiting is ", serial.in_waiting)
        proccessIncomingByte(serial.read())
    if button.fell :
        print("Button pushed")
        # advance to the next input
        # if nothing selected, then select the first relay
        if selectedAntenna == -1 :
            selectAntenna(1, selectedAntenna)
        else :
            newSelection = selectedAntenna + 1
            if newSelection > MAX_OUTPUTS :
                newSelection = 1
            selectAntenna(newSelection, selectedAntenna)
        queryAntennas()


# the following is just to give a "i am alive" heartbeat signal
    # led.value = True
    # time.sleep(0.25)
    # led.value = False
    # time.sleep(0.75)
    # selectAntenna(cnt % 3 + 1)
    # cnt = cnt + 1


    # print(ant1.value)
    # print(ant2.value)
    # print(ant3.value)

