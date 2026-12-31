
int ledPins[] = {2, 3, 4, 5, 6};

void setup() {
  Serial.begin(9600);

  for (int i = 0; i < 5; i++) {
    pinMode(ledPins[i], OUTPUT);
  }
}

void loop() {
  if (Serial.available() > 0) {
    int fingers = Serial.parseInt();

    fingers = constrain(fingers, 0, 5);

    for (int i = 0; i < 5; i++) {
      if (i < fingers) {
        digitalWrite(ledPins[i], HIGH);
      } else {
        digitalWrite(ledPins[i], LOW);
      }
    }

    while (Serial.available()) {
      Serial.read();
    }
  }
}
