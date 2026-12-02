#include "esp_timer.h"

int x=0;
int led=0;
void setup() {
  Serial.begin(921600);
  pinMode(2, OUTPUT);
}

void loop() {
  if(x%2000<100){
    digitalWrite(2, HIGH);
    led=1;
  }
  else{
    digitalWrite(2, LOW);
    led=0;
  }
  Serial.print(x);
  Serial.print(",");
  Serial.print(esp_timer_get_time());
  Serial.print(",");
  Serial.println(led);
  x+=1;
  delay(5);
}