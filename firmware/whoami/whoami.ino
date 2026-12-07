#include "Wire.h"

void setup() {
  Serial.begin(115200);
  Wire.begin();

  Wire.beginTransmission(0x68);
  Wire.write(0x75);
  Wire.endTransmission();
  Wire.requestFrom(0x68, 1);
  if(Wire.available()){
  byte requested_response = Wire.read();
  Serial.print("got: ");
  Serial.println(requested_response, HEX);}

  Wire.beginTransmission(0x69);
  Wire.write(0x75);
  Wire.endTransmission();
  Wire.requestFrom(0x69, 1);
  if(Wire.available()){
  byte requested_response = Wire.read();
  Serial.print("got: ");
  Serial.println(requested_response, HEX);}
}

void loop() {
}