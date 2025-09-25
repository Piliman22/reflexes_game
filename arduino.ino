const int ledPins[3] = {8, 9, 10};
const int buttonPins[3] = {2, 3, 4};

unsigned long reactionTimes[6]; // 反応時間を記録
const unsigned long TIMEOUT_MS = 5000; // タイムアウト時間（5秒）
const unsigned long PENALTY_TIME = 1000; // ペナルティ時間（1秒加算）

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
    unsigned long reactionTime = 0;
    bool penaltyApplied = false;

    // ボタン入力を待機（タイムアウトと間違いボタンチェック付き）
    while (true) {
      unsigned long currentTime = millis();
      
      // タイムアウトチェック
      if (currentTime - startTime > TIMEOUT_MS) {
        reactionTime = TIMEOUT_MS + PENALTY_TIME;
        penaltyApplied = true;
        Serial.print("Round ");
        Serial.print(round + 1);
        Serial.print(": LED ");
        Serial.print(ledIndex + 1);
        Serial.print(" タイムアウト！ペナルティ加算 反応時間: ");
        Serial.print(reactionTime);
        Serial.println(" ms");
        break;
      }

      // ボタン入力チェック
      for (int i = 0; i < 3; i++) {
        if (digitalRead(buttonPins[i]) == LOW) {
          if (i == ledIndex) {
            // 正しいボタンが押された
            reactionTime = currentTime - startTime;
            Serial.print("Round ");
            Serial.print(round + 1);
            Serial.print(": LED ");
            Serial.print(ledIndex + 1);
            Serial.print(" 反応時間: ");
            Serial.print(reactionTime);
            Serial.println(" ms");
          } else {
            // 間違ったボタンが押された
            reactionTime = (currentTime - startTime) + PENALTY_TIME;
            penaltyApplied = true;
            Serial.print("Round ");
            Serial.print(round + 1);
            Serial.print(": LED ");
            Serial.print(ledIndex + 1);
            Serial.print(" 間違ったボタン！ペナルティ加算 反応時間: ");
            Serial.print(reactionTime);
            Serial.println(" ms");
          }
          
          // ボタンが離されるまで待機
          while (digitalRead(buttonPins[i]) == LOW) {
            delay(10);
          }
          goto exitLoop; // 二重ループから抜ける
        }
      }
      delay(10); // CPU負荷軽減
    }
    
    exitLoop:
    digitalWrite(ledPins[ledIndex], LOW);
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