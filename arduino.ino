const int ledPins[2] = {8, 9};
const int buttonPins[2] = {2, 3};

unsigned long reactionTimes[6]; // 反応時間を記録

void setup() {
  for (int i = 0; i < 2; i++) {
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

    int ledIndex = random(0, 2);  // ランダムLED選択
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

  // PCから「restart」コマンドが来るまで待機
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