int x=0;
void setup() {
  Serial.begin(115200);
}

void loop() {
  Serial.print(x);
  Serial.print(",");
  Serial.println(micros());
  x+=1;
  delay(5);
}