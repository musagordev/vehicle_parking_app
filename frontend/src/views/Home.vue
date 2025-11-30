<script setup>
import HomeComponent from '@/components/HomeComponent.vue'
</script>

<template>
    <div class="container">
        <div class="mt-5">
            <h1><b> Welcome to Vehicle Parking Application</b></h1>
            <p> You can search available parking lots, and book a parking spot for your vehicle! </p>
            <p> Register now for convenience of parking world! </p>
        </div>
        <h2 class="mt-5"><b>Our Services</b></h2>
        <div class="row d-flex justify-content-center my-5">
            <div class="col-sm-4">
                <HomeComponent 
                title="Book a Parking Spot!" 
                content="Find a parking spot available for your car and book the parking spot in seconds.">
                </HomeComponent>
            </div>
            <div class="col-sm-4">
                <HomeComponent 
                title="Manage your Reservation!" 
                content="Check estimated cost of parking always, parked out your car and release the spot whenever you want.">
                </HomeComponent>
            </div>
            <div class="col-sm-4">
                <HomeComponent 
                title="Summary of your Reservations !" 
                content="Check your previous reservations from charts and tables. Observe your previous actions.">
                </HomeComponent>
            </div>
        </div>
                
    </div>
</template>

<style scoped>
    h1{
        text-align:center;
        margin-bottom:50px;
    }
    p{
        text-align:center;
    }
    h2{
        text-align:center;
    }
</style>