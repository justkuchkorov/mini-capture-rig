#include "Wire.h"

void setup() {
  Serial.begin(115200);
  Wire.begin();

  Wire.beginTransmission(0x68);
  Wire.write(0x6B);
  Wire.write(0);
  Wire.endTransmission();

  Wire.beginTransmission(0x69);
  Wire.write(0x6B);
  Wire.write(0);
  Wire.endTransmission();
}

void loop() {
  Wire.beginTransmission(0x68);
  Wire.write(0x3F);
  Wire.endTransmission();

  Wire.requestFrom(0x68, 2);
  uint8_t zHigh = Wire.read();
  uint8_t zLow = Wire.read();

  int16_t accel_z = (zHigh << 8) | zLow;
  Serial.println(accel_z);
  delay(100);



}