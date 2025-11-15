    fetch('/data')
      .then(response => response.json())
      .then(data => {
        new Chart(document.getElementById('adminChart'), {
          type: 'pie',
          data: {
            labels: data.labels,
            datasets: [{
              label: 'Sales',
              data: data.values,
              borderWidth: 1,
              backgroundColor: ['red', 'blue', 'green']
            }]
          },
          options: {
            scales: {
              y: { beginAtZero: true }
            }
          }
        });
      });

      fetch('/admin_appointment_data')
        .then(response => response.json())
        .then(data => {
          new Chart(document.getElementById('appointmentsChart'), {
            type: 'pie',
            data: {
              labels: data.labels,
              datasets: [{
                label: 'Appointments',
                data: data.values,
                borderWidth: 1,
                backgroundColor: ['rgba(63, 246, 31, 0.77)', 'rgba(236, 14, 14, 0.74)', 'rgba(8, 143, 221, 0.7)']
              }]
            },
            options: {
              scales: {
                y: { beginAtZero: true }
              }
            }
          });
        });
      fetch('/admin_pat_status')
        .then(response => response.json())
        .then(data => {
          new Chart(document.getElementById('patientStatusChart'), {
            type: 'pie',
            data: {
              labels: data.labels,
              datasets: [{
                data: data.values,
                borderWidth: 1,
                backgroundColor: [ 'rgba(236, 14, 14, 0.74)', 'rgba(8, 143, 221, 0.7)']
              }]
            },
            options: {
              scales: {
                y: { beginAtZero: true }
              }
            }
          });
        });
      fetch('/admin_doc_status')
        .then(response => response.json())
        .then(data => {
          new Chart(document.getElementById('docStatusChart'), {
            type: 'pie',
            data: {
              labels: data.labels,
              datasets: [{
                data: data.values,
                borderWidth: 1,
                backgroundColor: [ 'rgba(236, 14, 14, 0.74)', 'rgba(8, 143, 221, 0.7)']
              }]
            },
            options: {
              scales: {
                y: { beginAtZero: true }
              }
            }
          });
        });
      fetch('/admin_departments')
        .then(response => response.json())
        .then(data => {
          new Chart(document.getElementById('departmentsChart'), {
            type: 'pie',
            data: {
              labels: data.labels,
              datasets: [{
                data: data.values,
                borderWidth: 1,
                backgroundColor: [ 'rgba(236, 14, 14, 0.74)', 'rgba(8, 143, 221, 0.7)', 'rgba(63, 246, 31, 0.77)', 'rgba(221, 8, 143, 0.7)']
              }]
            },
            options: {
              scales: {
                y: { beginAtZero: true }
              }
            }
          });
        });

      fetch('/patient_appointment_history')
        .then(response => response.json())
        .then(data => {
          new Chart(document.getElementById('appointmentsChart_pat_dash'), {
            type: 'pie',
            data: {
              labels: data.labels,
              datasets: [{
                label: 'Appointments',
                data: data.values,
                borderWidth: 1,
                backgroundColor: ['rgba(63, 246, 31, 0.77)', 'rgba(236, 14, 14, 0.74)']
              }]
            },
            options: {
              scales: {
                y: { beginAtZero: true }
              }
            }
          });
        });