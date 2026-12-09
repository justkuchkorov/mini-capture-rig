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
  Wire.write(0x3B);
  Wire.endTransmission();

  Wire.requestFrom(0x68, 14);
  uint8_t xHigh = Wire.read();
  uint8_t xLow = Wire.read();
  uint8_t yHigh = Wire.read();
  uint8_t yLow = Wire.read();
  uint8_t zHigh = Wire.read();
  uint8_t zLow = Wire.read();
  uint8_t tempHigh = Wire.read();
  uint8_t tempLow = Wire.read();
  uint8_t gyroXHigh = Wire.read();
  uint8_t gyroXLow = Wire.read();
  uint8_t gyroYHigh = Wire.read();
  uint8_t gyroYLow = Wire.read();
  uint8_t gyroZHigh = Wire.read();
  uint8_t gyroZLow = Wire.read();

  int16_t accel_x = (xHigh << 8) | xLow;
  int16_t accel_y = (yHigh << 8) | yLow;
  int16_t accel_z = (zHigh << 8) | zLow;

  int16_t temp = (tempHigh << 8) | tempLow;

  int16_t gyro_x = (gyroXHigh << 8) | gyroXLow;
  int16_t gyro_y = (gyroYHigh << 8) | gyroYLow;
  int16_t gyro_z = (gyroZHigh << 8) | gyroZLow;

  Serial.print("Head: ");
  Serial.print(accel_x);
  Serial.print(", ");
  Serial.print(accel_y);
  Serial.print(", ");
  Serial.print(accel_z);
  Serial.print(", ");
  Serial.print(temp);
  Serial.print(", ");
  Serial.print(gyro_x);
  Serial.print(", ");
  Serial.print(gyro_y);
  Serial.print(", ");
  Serial.print(gyro_z);
  Serial.print("\n");

  Wire.beginTransmission(0x69);
  Wire.write(0x3B);
  Wire.endTransmission();

  Wire.requestFrom(0x69, 14);
  uint8_t xHigh2 = Wire.read();
  uint8_t xLow2 = Wire.read();
  uint8_t yHigh2 = Wire.read();
  uint8_t yLow2 = Wire.read();
  uint8_t zHigh2 = Wire.read();
  uint8_t zLow2 = Wire.read();
  uint8_t tempHigh2 = Wire.read();
  uint8_t tempLow2 = Wire.read();
  uint8_t gyroXHigh2 = Wire.read();
  uint8_t gyroXLow2 = Wire.read();
  uint8_t gyroYHigh2 = Wire.read();
  uint8_t gyroYLow2 = Wire.read();
  uint8_t gyroZHigh2 = Wire.read();
  uint8_t gyroZLow2 = Wire.read();

  int16_t accel_x2 = (xHigh2 << 8) | xLow2;
  int16_t accel_y2 = (yHigh2 << 8) | yLow2;
  int16_t accel_z2 = (zHigh2 << 8) | zLow2;

  int16_t temp2 = (tempHigh2 << 8) | tempLow2;

  int16_t gyro_x2 = (gyroXHigh2 << 8) | gyroXLow2;
  int16_t gyro_y2 = (gyroYHigh2 << 8) | gyroYLow2;
  int16_t gyro_z2 = (gyroZHigh2 << 8) | gyroZLow2;

  Serial.print("Wrist: ");
  Serial.print(accel_x2);
  Serial.print(", ");
  Serial.print(accel_y2);
  Serial.print(", ");
  Serial.print(accel_z2);
  Serial.print(", ");
  Serial.print(temp2);
  Serial.print(", ");
  Serial.print(gyro_x2);
  Serial.print(", ");
  Serial.print(gyro_y2);
  Serial.print(", ");
  Serial.println(gyro_z2);
  delay(100);

}