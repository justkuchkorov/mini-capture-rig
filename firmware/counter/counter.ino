#include "esp_timer.h"

int x=0;
void setup() {
  Serial.begin(115200);
}

void loop() {
  Serial.print(x);
  Serial.print(",");
  Serial.println(esp_timer_get_time());
  x+=1;
  delay(5);
}