<script setup>
    defineProps(['title','content'])
</script>

<template>
    <div class="card">
        <div class="card-body bg-light flex-wrap">
            <h4><b>{{title}}</b></h4>
            <p>{{content}}</p>
        </div>
    </div>
</template>

<style scoped>
    h4{
        text-align:center;
    }
    div .card{
        height:100%;
    }
</style>