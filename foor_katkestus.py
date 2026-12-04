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

nuppu_vajutati = False 


def nupu_katkestus(kanal):
    """KATKESTUS: seda funktsiooni kutsub teek ise välja kohe,
    kui nupu viigul tekib langev front (nuppu vajutatakse)."""
    global nuppu_vajutati
    if not nuppu_vajutati:
        nuppu_vajutati = True
        GPIO.output(SININE, GPIO.HIGH)  
        print("Nuppu vajutati")


def seadista():
    """Seadistab viigud ja registreerib nupule katkestuse"""
    GPIO.setmode(GPIO.BOARD)
    GPIO.setwarnings(False)
    for viik in LEDID:
        GPIO.setup(viik, GPIO.OUT, initial=GPIO.LOW)
    GPIO.setup(NUPP, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    GPIO.add_event_detect(NUPP, GPIO.FALLING,callback=nupu_katkestus, bouncetime=200)


def oota(sekundid):
    """Lihtsalt ootab - nuppu siin kontrollima ei pea, katkestus teeb selle ise"""
    time.sleep(sekundid)


def punane_faas():
    """Autode punane tuli (alati täpselt 5s)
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
    """Kollane vilgub 2 sekundi jooksul 3 korda."""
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
        print("Programm lõpetatud")
    finally:
        GPIO.cleanup()


main()
