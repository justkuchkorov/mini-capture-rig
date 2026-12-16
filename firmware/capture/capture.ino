#include "Wire.h"
#include <esp_timer.h>

int64_t last_time = 0;
int x = 0;
int led = 0;
int start;
int limit = 500;
int current = 0;
int count;
int32_t sum_gyro_x;
int32_t sum_gyro_y;
int32_t sum_gyro_z;

int32_t sum_gyro_x2;
int32_t sum_gyro_y2;
int32_t sum_gyro_z2;

void setup() {
  Serial.begin(921600);
  Wire.begin();
  Wire.setClock(400000);
  last_time = esp_timer_get_time();
  pinMode(2, OUTPUT);
  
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
  int64_t now = esp_timer_get_time();
  
  if(Serial.available()>0){
    char long_flash = Serial.read();
    Serial.print("got: ");
    Serial.println(long_flash);
    start = x;
    if(x - start >= 0 and x - start < 400){
      digitalWrite(2, HIGH);
      led=1;
    }
  }
  if(x-start>=400){
    if(x%2000<100){
      digitalWrite(2, HIGH);
      led=1;
    }
    else{
      digitalWrite(2, LOW);
      led=0;
    }
  }

  if (now - last_time >= 5000){
    if (x%200==0){
      Wire.beginTransmission(0x68);
    Wire.write(0x6B);
    Wire.write(0);
    Wire.endTransmission();

    Wire.beginTransmission(0x69);
    Wire.write(0x6B);
    Wire.write(0);
    Wire.endTransmission(); 
    }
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

  if(limit - current > 0){
    sum_gyro_x+=gyro_x;
    sum_gyro_y+=gyro_y; 
    sum_gyro_z+=gyro_z;

    sum_gyro_x2+=gyro_x2;
    sum_gyro_y2+=gyro_y2; 
    sum_gyro_z2+=gyro_z2;

    current+=1;
  }
  else{
    int16_t avg_offset_x = sum_gyro_x / limit;
    int16_t avg_offset_y = sum_gyro_y / limit;
    int16_t avg_offset_z = sum_gyro_z / limit;
    int16_t avg_offset_x2 = sum_gyro_x2 / limit;
    int16_t avg_offset_y2 = sum_gyro_y2 / limit;
    int16_t avg_offset_z2 = sum_gyro_z2 / limit;
    
    gyro_x = gyro_x - avg_offset_x;
    gyro_y = gyro_y - avg_offset_y;
    gyro_z = gyro_z - avg_offset_z;
    gyro_x2 = gyro_x2 - avg_offset_x2;
    gyro_y2 = gyro_y2 - avg_offset_y2;
    gyro_z2 = gyro_z2 - avg_offset_z2;

    count+=1;

    Serial.print(count);
    Serial.print(", ");
    Serial.print(now);
    Serial.print(", ");
    Serial.print(led);
    Serial.print(", ");
    Serial.print(accel_x);
    Serial.print(", ");
    Serial.print(accel_y);
    Serial.print(", ");
    Serial.print(accel_z);
    Serial.print(", ");
    Serial.print(gyro_x);
    Serial.print(", ");
    Serial.print(gyro_y);
    Serial.print(", ");  
    Serial.print(gyro_z);
    Serial.print(", ");
    Serial.print(accel_x2);
    Serial.print(", ");
    Serial.print(accel_y2);
    Serial.print(", ");
    Serial.print(accel_z2);
    Serial.print(", ");
    Serial.print(gyro_x2);
    Serial.print(", ");
    Serial.print(gyro_y2);
    Serial.print(", ");  
    Serial.println(gyro_z2);

    last_time = now;
    x+=1;
  }
  } 
}