<section id="trace">
<div><small>Illustrative lab report</small><h2>Two starts, one change in sequence</h2>
<p>Both captures use the same time reference. The input supply crosses 2.5 V at 0 ms. These example values illustrate how to compare traces.</p></div>
<div>
<table class="trace">
<caption>Cold-start timing from power-on</caption>
<thead><tr><th scope="col">Event</th><th scope="col">Passing boot</th><th scope="col">Failed boot</th></tr></thead>
<tbody>
<tr><th scope="row">Power good</th><td>8 ms</td><td>15 ms</td></tr>
<tr><th scope="row">Reset release</th><td>12 ms</td><td>12 ms</td></tr>
<tr><th scope="row">Reset relative to power good</th><td>4 ms after</td><td>3 ms before</td></tr>
<tr><th scope="row">First UART byte</th><td>54 ms</td><td>None in the next 500 ms</td></tr>
</tbody>
</table>
<h3>Decision for the design review</h3>
<p>Hold the reset circuit change. The sequence reversed, but the shared power-good signal alone cannot identify which supply arrived late. Measure the processor’s required rails and clock at reset release before attributing the failure to the board.</p>
</div>
</section>
