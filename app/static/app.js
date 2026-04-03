const button = document.getElementById('get-location');
if (button) {
  button.addEventListener('click', () => {
    if (!navigator.geolocation) {
      alert('Geolocation is not supported on this device/browser.');
      return;
    }

    button.disabled = true;
    button.textContent = 'Locating...';

    navigator.geolocation.getCurrentPosition(
      (position) => {
        document.getElementById('lat').value = position.coords.latitude.toFixed(6);
        document.getElementById('lng').value = position.coords.longitude.toFixed(6);
        document.getElementById('accuracy').value = position.coords.accuracy.toFixed(1);
        button.textContent = 'Location Captured';
      },
      (error) => {
        alert(`Unable to fetch location: ${error.message}`);
        button.disabled = false;
        button.textContent = 'Get Current Location';
      },
      { enableHighAccuracy: true, timeout: 10000 }
    );
  });
}
