/** @odoo-module **/

import { rpc } from "@web/core/network/rpc";

let img_data = false;
let img_data_base64 = false;
let image_list = [];
let longitude = 0;
let latitude = 0;

function saveAndClose() {
    for (let i = 0; i < 3; i++) {
        Webcam.snap(function (data) {
            img_data = data;
            // Display Snap besides Live WebCam Preview
            img_data_base64 = img_data.split(",")[1];
        });
        image_list.push(img_data_base64);
    }
    Webcam.reset();
    const liveWebcam = document.getElementById("live_webcam");
    if (liveWebcam) {
        liveWebcam.innerHTML = '<img src="' + img_data + '"/>';
    }
    getLocation();
}

async function actionAttend(imageList, lat, long) {
    try {
        const result = await rpc('/web/dataset/call_kw/hr.attendance/action_attend_js', {
            model: 'hr.attendance',
            method: 'action_attend_js',
            args: [imageList, lat, long],
            kwargs: {}
        });

        const successMsg = document.getElementById('info_message_attendance_success');
        const warningMsg = document.getElementById('info_message_attendance_warning');
        const containerCam = document.querySelector('.container-cam');
        const liveWebcam = document.getElementById('live_webcam');

        if (result) {
            if (successMsg) successMsg.style.display = 'block';
            if (containerCam) containerCam.style.display = 'none';
        } else {
            if (warningMsg) {
                warningMsg.style.display = 'block';
                setTimeout(() => {
                    warningMsg.style.display = 'none';
                }, 3500);
            }
            if (liveWebcam) liveWebcam.style.display = 'none';
        }
    } catch (error) {
        console.error("Error during attendance action:", error);
    }
}

function getLocation() {
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(function (position) {
            latitude = position.coords.latitude;
            longitude = position.coords.longitude;
            console.log(latitude + '  long ..' + longitude);
            actionAttend(image_list, latitude, longitude);
        });
    } else {
        console.log("Geolocation is not supported by this browser.");
    }
}

// Initialize event listener when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    const btnAttend = document.querySelector('.btn-link-attend');
    if (btnAttend) {
        btnAttend.addEventListener('click', function (e) {
            img_data = false;
            image_list = [];
            const liveWebcam = document.getElementById("live_webcam");
            if (!liveWebcam) return;

            const w = liveWebcam.offsetWidth;
            const h = liveWebcam.offsetHeight;
            liveWebcam.style.display = 'block';
            console.log('WWWWWWW', w, h);
            const screen_width = screen.width;
            console.log(screen_width);
            Webcam.set({
                width: w,
                height: h,
                dest_width: w,
                dest_height: h,
                image_format: "jpeg",
                jpeg_quality: 95,
                force_flash: false,
                fps: 60,
                swfURL: "/nthub_hr_cam_attendance/static/src/lib/webcam.swf",
            });
            Webcam.attach('#live_webcam');
            console.log('WWWWWWW', w);
            setTimeout(saveAndClose, 5000);
        });
    }
});

