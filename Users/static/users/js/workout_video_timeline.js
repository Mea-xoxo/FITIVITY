document.addEventListener('DOMContentLoaded', function () {

    const video = document.getElementById('workout-video-preview');

    if (!video) return;

    const currentTime = document.getElementById('current-video-time');

    const startButton = document.getElementById('set-start-time');
    const endButton = document.getElementById('set-end-time');

    const startField = document.getElementById('id_start_time');
    const endField = document.getElementById('id_end_time');

    video.addEventListener('timeupdate', function () {
        currentTime.textContent = video.currentTime.toFixed(2);
    });

    startButton.addEventListener('click', function () {
        startField.value = video.currentTime.toFixed(2);
    });

    endButton.addEventListener('click', function () {
        endField.value = video.currentTime.toFixed(2);
    });

});