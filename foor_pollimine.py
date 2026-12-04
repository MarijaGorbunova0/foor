import RPi.GPIO as GPIO
import time

AUTO_PUNANE = 11
AUTO_KOLLANE = 13
AUTO_ROHELINE = 15
JALA_PUNANE = 16
JALA_ROHELINE = 18
SININE = 22
NUPP = 37

LEDID = (AUTO_PUNANE, AUTO_KOLLANE, AUTO_ROHELINE, JALA_PUNANE, JALA_ROHELINE, SININE)

POLLIMISE_SAMM = 0.01 
nuppu_vajutati = False  


def seadista():
    """Seadistab viigud: LEDid väljundiks, nupp sisendiks"""
    GPIO.setmode(GPIO.BOARD)
    GPIO.setwarnings(False)
    for viik in LEDID:
        GPIO.setup(viik, GPIO.OUT, initial=GPIO.LOW)
    GPIO.setup(NUPP, GPIO.IN, pull_up_down=GPIO.PUD_UP)


def kontrolli_nuppu():
    """POLLIMINE: küsime nupult ise, mis tema olek praegu on"""
    global nuppu_vajutati
    if GPIO.input(NUPP) == GPIO.LOW and not nuppu_vajutati:
        nuppu_vajutati = True
        GPIO.output(SININE, GPIO.HIGH)  
        print("Nuppu vajutati")


def oota(sekundid):
    """Ootab täpselt etteantud aja, kontrollides vahepeal pidevalt nuppu"""
    lopp = time.monotonic() + sekundid
    while time.monotonic() < lopp:
        kontrolli_nuppu()
        time.sleep(POLLIMISE_SAMM)


def punane_faas():
    """autode punane tuli (alati täpselt 5 s).
    kui nuppu on vajutatud, saavad jalakäijad selle aja sees rohelise"""
    global nuppu_vajutati
    GPIO.output(AUTO_PUNANE, GPIO.HIGH)

    if nuppu_vajutati:
        oota(1)  
        nuppu_vajutati = False
        GPIO.output(SININE, GPIO.LOW)
        GPIO.output(JALA_PUNANE, GPIO.LOW)
        GPIO.output(JALA_ROHELINE, GPIO.HIGH)
        oota(3)  
        GPIO.output(JALA_ROHELINE, GPIO.LOW)
        GPIO.output(JALA_PUNANE, GPIO.HIGH)
        oota(1)  
    else:
        oota(5)

    GPIO.output(AUTO_PUNANE, GPIO.LOW)


def kollane_vilgub():
    """kollane vilgub 2 sekundi jooksul 3 korda"""
    for _ in range(3):
        GPIO.output(AUTO_KOLLANE, GPIO.HIGH)
        oota(1 / 3)
        GPIO.output(AUTO_KOLLANE, GPIO.LOW)
        oota(1 / 3)


def main():
    seadista()
    GPIO.output(JALA_PUNANE, GPIO.HIGH) 
    try:
        while True:
            punane_faas()                         

            GPIO.output(AUTO_KOLLANE, GPIO.HIGH) 
            oota(1)
            GPIO.output(AUTO_KOLLANE, GPIO.LOW)

            GPIO.output(AUTO_ROHELINE, GPIO.HIGH)  
            oota(5)
            GPIO.output(AUTO_ROHELINE, GPIO.LOW)

            kollane_vilgub()                      
    except KeyboardInterrupt:
        print("programm lõpetatud")
    finally:
        GPIO.cleanup()


main()
