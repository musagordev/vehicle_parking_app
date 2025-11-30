<script setup>
    import { Bar } from 'vue-chartjs'
    import { Chart, Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale } from 'chart.js';

    Chart.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale)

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
        <Bar :data="chartData" :options="options" />
    </div>
</template>

<style scoped>
.chart-wrapper { position: relative; height: 300px; width: 100%; }
</style>