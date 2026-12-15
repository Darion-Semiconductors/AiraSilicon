<section id="monitor-study">
<div><small>Software experiment</small><h2>Can a monitor recognise two identical transfers?</h2>
<p>We compared two counting rules against a reference model for all 256 possible ready sequences across eight clock edges. This is a Python model of a synthetic interface. It measures monitor behaviour without a client design or physical board.</p></div>
<div>
<h3>Test conditions</h3>
<p>Valid stays high. The sender repeats the sequence 0x35, 0x35, 0x36 and advances only when ready is high. The reference records the word on each accepted edge. A mismatch means the recorded sequence differs in value or length.</p>
<table class="trace">
<caption>Illustrative trace with valid high on every edge</caption>
<thead><tr><th scope="col">Rising edge</th><th scope="col">Ready</th><th scope="col">Word</th><th scope="col">Record?</th></tr></thead>
<tbody>
<tr><th scope="row">10</th><td>0</td><td>0x35</td><td>No</td></tr>
<tr><th scope="row">11</th><td>0</td><td>0x35</td><td>No</td></tr>
<tr><th scope="row">12</th><td>1</td><td>0x35</td><td>Yes</td></tr>
<tr><th scope="row">13</th><td>1</td><td>0x35</td><td>Yes</td></tr>
</tbody>
</table>
<p>Edge 12 completes the stalled transfer. Edge 13 accepts a second word with the same value. A monitor that samples every valid edge reports four words. A monitor that removes duplicate values reports one. The receiver accepted two.</p>
<table class="trace">
<caption>Results across 256 ready sequences</caption>
<thead><tr><th scope="col">Counting rule</th><th scope="col">Matches</th><th scope="col">Mismatches</th></tr></thead>
<tbody>
<tr><th scope="row">Record every valid edge</th><td>1</td><td>255</td></tr>
<tr><th scope="row">Drop consecutive identical accepted words</th><td>9</td><td>247</td></tr>
</tbody>
</table>
<h3>Why only nine matches?</h3>
<p>With no accepted words, both the reference and the second monitor record nothing. Exactly one word can be accepted in eight different positions. Every other sequence accepts the first two words, both 0x35, and the second monitor drops one.</p>
<p>The first rule works only when ready stays high throughout. In a regression, compare transfers at the handshake edge and check payload stability separately. These counts depend on the chosen stimulus. They do not estimate a product failure rate.</p>
<details><summary>Run the experiment in Python 3</summary>
<p>Save the code as handshake.py and run <code>python3 handshake.py</code>. The output lists the sequence count and the two mismatch counts in table order.</p>
<pre tabindex="0" aria-label="Python experiment source"><code>@source</code></pre></details>
<a class="resource-link" href="@github/rtl-verification/blob/main/handshake.py">View the Python source on GitHub ↗</a>
</div>
</section>
