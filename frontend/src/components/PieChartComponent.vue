<script setup>
import { Pie } from 'vue-chartjs'
import { Chart as ChartJS, ArcElement, Tooltip, Legend, Title } from 'chart.js'

ChartJS.register(ArcElement, Tooltip, Legend, Title)

const props = defineProps({
  chartData: {
    type: Object,
    required: true
  },
  options: {
    type: Object,
    default: () => ({
      responsive: true,
      maintainAspectRatio: false
    })
  }
})
</script>

<template>
  <div class="chart-wrapper">
    <Pie :data="chartData" :options="options" />
  </div>
</template>

<style scoped>
.chart-wrapper {
  position: relative;
  height: 100%; 
  width: 100%;
  min-height: 300px; 
}
</style>