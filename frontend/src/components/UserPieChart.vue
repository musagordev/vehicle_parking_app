<script setup>
import { computed } from 'vue'
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js'
import { Pie } from 'vue-chartjs'

ChartJS.register(ArcElement, Tooltip, Legend)
const props = defineProps(['reservations', 'parkingLots'])

const userLocationStats = computed(() => {
    if (!props.reservations || !props.parkingLots || props.reservations.length === 0) return null;
    const stats = {};

    props.reservations.forEach(res => {
        const lot = props.parkingLots.find(l => 
        l.parkingspots?.some(spot => spot.parking_spot_id === res.spot_id)
        );

        const locationName = lot.prime_location_name
        stats[locationName] = (stats[locationName] || 0) + 1;
    })

    return {
        labels: Object.keys(stats), 
        datasets: [
            {
                backgroundColor: ['#41B883', '#E46651', '#00D8FF', '#DD1B16', '#FFCE56', '#8e44ad', '#3498db'],
                data: Object.values(stats)
            }
        ]
    }
})

    const chartOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { position: 'bottom' },
            title: { display: true, text: 'Location Preference By User' }
        }
    }
</script>

<template>
  <div class="chart-container">
    <Pie v-if="userLocationStats" :data="userLocationStats" :options="chartOptions" />
    <p v-else class="text-center text-muted mt-5">No data about this user</p>
  </div>
</template>

<style scoped>
.chart-container {
  position: relative;
  height: 100%;
  width: 100%;
  min-height: 200px;
}
</style>