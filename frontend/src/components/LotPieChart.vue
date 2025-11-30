<script setup>
import { computed } from 'vue'
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js'
import { Pie } from 'vue-chartjs'

ChartJS.register(ArcElement, Tooltip, Legend)

const props = defineProps(['parkingLot'])

const chartData = computed(() => {
  if (!props.parkingLot || !props.parkingLot.parkingspots) {
    return { labels: [], datasets: [] }
  }

  const occupied = props.parkingLot.parkingspots.filter(s => s.status_code === 'O').length
  const available = props.parkingLot.parkingspots.filter(s => s.status_code === 'A' && s.is_active).length

  return {
    labels: ['Occupied', 'Available'],
    datasets: [
      {
        backgroundColor: ['red', 'green'], // Kırmızı, Yeşil
        data: [occupied, available]
      }
    ]
  }
})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false, 
  plugins: {
    legend: {
      position: 'bottom' 
    }
  }
}
</script>

<template>
  <div class="chart-container">
    <Pie v-if="parkingLot" :data="chartData" :options="chartOptions" />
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