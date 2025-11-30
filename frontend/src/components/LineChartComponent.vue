<script setup>
    import { Line } from 'vue-chartjs'
    import { Chart, Title, Tooltip, Legend, PointElement, LineElement, CategoryScale, LinearScale } from 'chart.js';

    Chart.register(Title, Tooltip, Legend, PointElement, LineElement, CategoryScale, LinearScale)

    defineProps(['chartData', 'options'])
</script>

<template>
    <div class="chart-wrapper">
        <Line :data="chartData" :options="options" />
    </div>
</template>

<style scoped>
.chart-wrapper { position: relative; height: 300px; width: 100%; }
</style>