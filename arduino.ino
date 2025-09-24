const int ledPins[3] = {8, 9, 10};
const int buttonPins[3] = {2, 3, 4};

unsigned long reactionTimes[6]; // 反応時間を記録

void setup() {
  for (int i = 0; i < 3; i++) {
    pinMode(ledPins[i], OUTPUT);
    pinMode(buttonPins[i], INPUT_PULLUP);
  }
  Serial.begin(9600);
  randomSeed(analogRead(A0));
}

void playGame() {
  for (int round = 0; round < 6; round++) {
    int delayTime = random(1000, 3000); // ランダム待機
    delay(delayTime);

    int ledIndex = random(0, 3);  // ランダムLED選択
    digitalWrite(ledPins[ledIndex], HIGH);
    unsigned long startTime = millis();

    // 対応ボタンが押されるまで待機
    while (digitalRead(buttonPins[ledIndex]) != LOW) {
      // 何もしない
    }

    unsigned long reactionTime = millis() - startTime;
    digitalWrite(ledPins[ledIndex], LOW);

    // 結果をシリアルモニタに出力
    Serial.print("Round ");
    Serial.print(round + 1);
    Serial.print(": LED ");
    Serial.print(ledIndex + 1);
    Serial.print(" 反応時間: ");
    Serial.print(reactionTime);
    Serial.println(" ms");

    reactionTimes[round] = reactionTime;
    delay(500);
  }

  Serial.println("End of game. Please enter your name on the PC.");
}

void loop() {
  playGame();
  while (true) {
    if (Serial.available()) {
      String cmd = Serial.readStringUntil('\n');
      cmd.trim();
      if (cmd == "restart") {
        break; // ループ抜けて再スタート
      }
    }
    delay(100);
  }
}