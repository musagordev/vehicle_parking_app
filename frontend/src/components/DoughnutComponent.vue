<script setup>
    import { Doughnut } from 'vue-chartjs'
    import { Chart, Tooltip, Legend, ArcElement } from 'chart.js';

    Chart.register(Tooltip, Legend, ArcElement)

    defineProps(['chartData', 'options'])
</script>

<template>
    <div class="chart-wrapper">
        <Doughnut :data="chartData" :options="options" />
    </div>
</template>

<style scoped>
.chart-wrapper { position: relative; height: 300px; width: 100%; }
</style>