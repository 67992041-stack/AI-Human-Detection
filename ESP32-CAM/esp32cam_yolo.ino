
#include <Arduino.h>
#include "esp_camera.h"
#include <WiFi.h>
#include "esp_http_server.h"

// ======================================
// WIFI SETTINGS
// ======================================

const char* ssid = "okok";
const char* password = "meenahahaha";

// ======================================
// AI THINKER ESP32-CAM PIN CONFIGURATION
// ======================================

#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM   -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27

#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5

#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22

// ======================================
// STREAM SETTINGS
// ======================================

static const char* STREAM_CONTENT_TYPE =
    "multipart/x-mixed-replace;boundary=frame";

static const char* STREAM_BOUNDARY =
    "\r\n--frame\r\n";

static const char* STREAM_PART =
    "Content-Type: image/jpeg\r\n"
    "Content-Length: %u\r\n\r\n";

httpd_handle_t camera_httpd = NULL;

// ======================================
// CAMERA INITIALIZATION
// ======================================

bool startCamera() {

    camera_config_t config;

    config.ledc_channel = LEDC_CHANNEL_0;
    config.ledc_timer = LEDC_TIMER_0;

    config.pin_d0 = Y2_GPIO_NUM;
    config.pin_d1 = Y3_GPIO_NUM;
    config.pin_d2 = Y4_GPIO_NUM;
    config.pin_d3 = Y5_GPIO_NUM;
    config.pin_d4 = Y6_GPIO_NUM;
    config.pin_d5 = Y7_GPIO_NUM;
    config.pin_d6 = Y8_GPIO_NUM;
    config.pin_d7 = Y9_GPIO_NUM;

    config.pin_xclk = XCLK_GPIO_NUM;
    config.pin_pclk = PCLK_GPIO_NUM;
    config.pin_vsync = VSYNC_GPIO_NUM;
    config.pin_href = HREF_GPIO_NUM;

    config.pin_sccb_sda = SIOD_GPIO_NUM;
    config.pin_sccb_scl = SIOC_GPIO_NUM;

    config.pin_pwdn = PWDN_GPIO_NUM;
    config.pin_reset = RESET_GPIO_NUM;

    config.xclk_freq_hz = 20000000;

    config.pixel_format = PIXFORMAT_JPEG;

    // Low-load camera settings
    config.frame_size = FRAMESIZE_QVGA;
    config.jpeg_quality = 15;
    config.fb_count = 1;

    if (psramFound()) {
        config.fb_location = CAMERA_FB_IN_PSRAM;
        config.grab_mode = CAMERA_GRAB_LATEST;
        Serial.println("PSRAM detected");
    } else {
        config.fb_location = CAMERA_FB_IN_DRAM;
        config.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
        Serial.println("PSRAM not detected");
    }

    esp_err_t err = esp_camera_init(&config);

    if (err != ESP_OK) {
        Serial.printf(
            "Camera initialization failed: 0x%x\n",
            err
        );
        return false;
    }

    Serial.println("Camera initialized successfully!");

    sensor_t* sensor = esp_camera_sensor_get();

    if (sensor != NULL) {
        sensor->set_framesize(sensor, FRAMESIZE_QVGA);
    }

    return true;
}

// ======================================
// ROOT PAGE
// ======================================

static esp_err_t index_handler(httpd_req_t* req) {

    const char html[] =
        "<!DOCTYPE html>"
        "<html>"
        "<head>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>ESP32-CAM YOLO</title>"
        "<style>"
        "body{background:#20242b;color:white;text-align:center;"
        "font-family:Arial;padding:20px;}"
        "img{width:100%;max-width:640px;border-radius:10px;}"
        "</style>"
        "</head>"
        "<body>"
        "<h2>ESP32-CAM YOLO SYSTEM</h2>"
        "<p>Camera Live Stream</p>"
        "<img src='/stream'>"
        "</body>"
        "</html>";

    httpd_resp_set_type(req, "text/html");

    return httpd_resp_send(
        req,
        html,
        HTTPD_RESP_USE_STRLEN
    );
}

// ======================================
// CAPTURE ONE IMAGE
// ======================================

static esp_err_t capture_handler(httpd_req_t* req) {

    camera_fb_t* fb = esp_camera_fb_get();

    if (!fb) {
        httpd_resp_send_500(req);
        return ESP_FAIL;
    }

    httpd_resp_set_type(req, "image/jpeg");

    esp_err_t res = httpd_resp_send(
        req,
        (const char*)fb->buf,
        fb->len
    );

    esp_camera_fb_return(fb);

    return res;
}

// ======================================
// MJPEG STREAM
// ======================================

static esp_err_t stream_handler(httpd_req_t* req) {

    camera_fb_t* fb = NULL;

    esp_err_t res = ESP_OK;

    char part_buf[64];

    httpd_resp_set_type(
        req,
        STREAM_CONTENT_TYPE
    );

    httpd_resp_set_hdr(
        req,
        "Access-Control-Allow-Origin",
        "*"
    );

    httpd_resp_set_hdr(
        req,
        "Cache-Control",
        "no-cache"
    );

    while (true) {

        fb = esp_camera_fb_get();

        if (!fb) {
            Serial.println("Camera capture failed");
            res = ESP_FAIL;
            break;
        }

        res = httpd_resp_send_chunk(
            req,
            STREAM_BOUNDARY,
            strlen(STREAM_BOUNDARY)
        );

        if (res != ESP_OK) {
            esp_camera_fb_return(fb);
            fb = NULL;
            break;
        }

        size_t hlen = snprintf(
            part_buf,
            sizeof(part_buf),
            STREAM_PART,
            fb->len
        );

        res = httpd_resp_send_chunk(
            req,
            part_buf,
            hlen
        );

        if (res == ESP_OK) {

            res = httpd_resp_send_chunk(
                req,
                (const char*)fb->buf,
                fb->len
            );
        }

        esp_camera_fb_return(fb);
        fb = NULL;

        if (res != ESP_OK) {
            break;
        }
    }

    Serial.println("Stream client disconnected");

    return res;
}

// ======================================
// START WEB SERVER
// ======================================

void startCameraServer() {

    httpd_config_t config = HTTPD_DEFAULT_CONFIG();

    config.server_port = 80;
    config.ctrl_port = 32768;
    config.max_uri_handlers = 4;
    config.stack_size = 8192;

    httpd_uri_t index_uri = {
        .uri = "/",
        .method = HTTP_GET,
        .handler = index_handler,
        .user_ctx = NULL
    };

    httpd_uri_t stream_uri = {
        .uri = "/stream",
        .method = HTTP_GET,
        .handler = stream_handler,
        .user_ctx = NULL
    };

    httpd_uri_t capture_uri = {
        .uri = "/capture",
        .method = HTTP_GET,
        .handler = capture_handler,
        .user_ctx = NULL
    };

    if (httpd_start(&camera_httpd, &config) == ESP_OK) {

        httpd_register_uri_handler(
            camera_httpd,
            &index_uri
        );

        httpd_register_uri_handler(
            camera_httpd,
            &stream_uri
        );

        httpd_register_uri_handler(
            camera_httpd,
            &capture_uri
        );

        Serial.println("Camera HTTP Server Started");
    } else {
        Serial.println("HTTP Server Start Failed");
    }
}

// ======================================
// WIFI CONNECTION
// ======================================

bool connectWiFi() {

    Serial.println();
    Serial.println("Connecting to WiFi...");

    WiFi.mode(WIFI_STA);
    WiFi.setSleep(false);

    WiFi.begin(ssid, password);

    unsigned long startTime = millis();

    while (WiFi.status() != WL_CONNECTED &&
           millis() - startTime < 20000) {

        delay(500);
        Serial.print(".");
    }

    Serial.println();

    if (WiFi.status() != WL_CONNECTED) {
        Serial.println("WiFi connection failed!");
        return false;
    }

    Serial.println("WiFi connected!");

    Serial.print("IP Address: ");
    Serial.println(WiFi.localIP());

    return true;
}

// ======================================
// SETUP
// ======================================

void setup() {

    Serial.begin(115200);

    delay(1000);

    Serial.println();
    Serial.println("==============================");
    Serial.println(" ESP32-CAM YOLO SYSTEM");
    Serial.println("==============================");

    // Start camera
    if (!startCamera()) {
        Serial.println("Camera error. Restarting...");
        delay(5000);
        ESP.restart();
    }

    // Connect WiFi
    if (!connectWiFi()) {
        Serial.println("WiFi error. Restarting...");
        delay(5000);
        ESP.restart();
    }

    // Start web server
    startCameraServer();

    Serial.println();
    Serial.println("==============================");
    Serial.println(" ESP32-CAM READY");
    Serial.println("==============================");

    Serial.print("Dashboard: http://");
    Serial.println(WiFi.localIP());

    Serial.print("Video Stream: http://");
    Serial.print(WiFi.localIP());
    Serial.println("/stream");

    Serial.print("Capture: http://");
    Serial.print(WiFi.localIP());
    Serial.println("/capture");

    Serial.println("==============================");
}

// ======================================
// LOOP
// ======================================

void loop() {

    delay(1000);

}
