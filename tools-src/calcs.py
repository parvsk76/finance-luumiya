"""Calculator definitions: fields, educational content and FAQs. Worked examples are computed with fx.py."""
from fx import *

def F(id, label, v, mn, mx, step, u='', hint=''):
    return dict(id=id, label=label, v=v, min=mn, max=mx, step=step, u=u, hint=hint)

def S(id, label, opts, v, hint=''):
    return dict(id=id, label=label, opts=opts, v=v, sel=True, hint=hint)

CALCS = []
def add(**k): CALCS.append(k)

# ------------------------------------------------------------------------------------------ SIP
g, inv = sip_fv(10000, 12, 15), 10000 * 180
add(slug='sip-calculator', key='sip', icon='sip', name='SIP Calculator', short='Monthly investment growth',
    title='SIP Calculator: Estimate Mutual Fund Returns',
    desc='Free SIP calculator for India. See how a monthly investment can grow, with a year-by-year chart, invested amount, estimated returns and wealth multiple.',
    fields=[F('p', 'Monthly investment', 10000, 500, 500000, 500, '₹'), F('r', 'Expected annual return', 12, 1, 30, .5, '%'), F('y', 'Time period', 15, 1, 40, 1, 'years')],
    intro=['A Systematic Investment Plan, or SIP, moves a fixed amount from your bank account into a mutual fund on a set date every month. This calculator shows what that habit could grow into if the fund earned a steady annual return. You change the monthly amount, the return you assume and the number of years, and the result, chart and table update instantly.',
           'The tool is built for planning, not prediction. Equity markets move up and down, so the real path will never be a smooth line. Use the output to compare scenarios: what happens if you invest ₹2,000 more each month, wait two more years, or assume a lower return than you hope for.'],
    how=['The calculator uses the future value of an annuity due, because a SIP instalment is invested at the start of each month. With monthly rate i (annual return divided by 12 and 100) and n total instalments, the maturity value is <strong>FV = P × [((1 + i)<sup>n</sup> − 1) ÷ i] × (1 + i)</strong>, where P is the monthly amount. Invested amount is simply P × n, and estimated returns are the difference.',
         'Returns are quoted as a nominal annual figure and compounded monthly. Real funds publish XIRR, which accounts for the exact date of each instalment, so a statement from your fund house can differ slightly from this estimate.'],
    example=f'Suppose you invest ₹10,000 every month for 15 years at an assumed 12% a year. You put in ₹{inv:,} in total. At the end of the period the estimated value is {inr(g)}, so about {inr(g - inv)} comes from compounding rather than from your pocket. Stretch the same plan to 20 years and the value rises to {inr(sip_fv(10000, 12, 20))}, which shows how much extra time contributes.',
    who=['Salaried investors who want to build a long-term corpus from a monthly surplus.', 'Beginners deciding how much to start with and for how long.', 'Parents and goal planners comparing a few return assumptions before committing.'],
    mistakes=['Assuming a high return such as 15% for every year. A conservative 8-10% for debt-heavy funds and 10-12% for equity funds is more prudent for planning.', 'Stopping the SIP after a market fall. Falling markets let the same amount buy more units, which often helps later.', 'Ignoring inflation. A corpus of ₹50 lakh in 15 years buys less than ₹50 lakh does today.', 'Forgetting taxes and expense ratios, which reduce the amount you actually keep.'],
    faqs=[('What is a good SIP amount to start with?', 'Many planners suggest investing 10 to 20 percent of monthly take-home pay after building an emergency fund. If that feels heavy, start with ₹500 or ₹1,000 and raise it every year with your income.'),
          ('Is the result of this SIP calculator guaranteed?', 'No. Mutual fund returns are not guaranteed and change with markets. The calculator multiplies your inputs by a fixed rate, so treat the answer as an illustration of compounding and not as a promise.'),
          ('What return should I assume for an equity SIP?', 'Long-term equity index returns in India have been in the low-to-mid teens over very long periods, but individual decades vary widely. For planning, using 10 to 12 percent is a sensible, not-too-optimistic range.'),
          ('Does SIP work better than lump sum investing?', 'A SIP spreads purchases across market highs and lows and suits people who earn monthly. A lump sum can do better in a steadily rising market. The two are complementary, and you can compare them using our lump sum calculator.'),
          ('Can I change or pause my SIP?', 'Yes. Most fund houses let you pause, stop or modify a SIP with a few days of notice. Check the exit load and the fund\'s rules before redeeming units.')],
    rel=['stepup-sip-calculator', 'lumpsum-calculator', 'goal-sip-calculator'], guides=['guide-sip-step-up', 'guide-mutual-fund-basics', 'guide-asset-allocation'])

# ------------------------------------------------------------------------------------------ STEP-UP
sb, si = stepup(10000, 10, 12, 15)
add(slug='stepup-sip-calculator', key='stepup', icon='stepup', name='Step-Up SIP Calculator', short='SIP that grows each year',
    title='Step-Up SIP Calculator: Raise Your SIP Every Year',
    desc='Step-up SIP calculator showing how increasing your monthly SIP by a fixed percentage every year can lift your final corpus compared with a flat SIP.',
    fields=[F('p', 'Starting monthly SIP', 10000, 500, 300000, 500, '₹'), F('s', 'Annual step-up', 10, 0, 30, 1, '%'), F('r', 'Expected annual return', 12, 1, 30, .5, '%'), F('y', 'Time period', 15, 1, 40, 1, 'years')],
    intro=['Your income rarely stays flat, so your investments should not either. A step-up SIP raises the monthly amount by a fixed percentage once a year, for example 10 percent. This calculator shows the corpus a step-up plan can build and compares it with a normal SIP that never increases.',
           'Step-up investing is one of the simplest ways to reach a bigger goal without a painful jump in your budget. A small annual increase feels almost invisible, yet over fifteen or twenty years it can add a very large amount to the final value.'],
    how=['The calculator simulates every month. In year one it invests your starting amount each month and compounds at the monthly rate. At the end of each year the SIP amount is multiplied by (1 + step-up %). The balance after each month is (previous balance + instalment) × (1 + monthly rate).',
         'The extra gain shown is the difference between the step-up corpus and what a flat SIP of the starting amount would build over the same period and at the same return, so you can see exactly what the yearly increase contributes.'],
    example=f'Start with ₹10,000 a month, raise it by 10% every year and assume 12% annual returns for 15 years. You invest {inr(si)} in total and the estimated corpus is {inr(sb)}. A flat ₹10,000 SIP would reach {inr(sip_fv(10000, 12, 15))}, so the step-up adds roughly {inr(sb - sip_fv(10000, 12, 15))} to the outcome.',
    who=['Early-career professionals who expect regular salary increments.', 'Investors who want an ambitious corpus without starting with a very high SIP.', 'Anyone planning for retirement or a child\'s education across 15 years or more.'],
    mistakes=['Choosing a step-up that you cannot sustain. Pick a rate you are confident your income will support.', 'Forgetting to set up the step-up in your fund app. Many platforms let you enable it at the start or add it later.', 'Applying the same step-up to every goal. Short goals do not benefit much from steep increases.'],
    faqs=[('What is a step-up SIP?', 'It is a SIP whose monthly amount rises automatically by a fixed percentage or a fixed rupee amount at set intervals, usually every year.'),
          ('How much step-up is reasonable?', 'Many investors match it to their expected salary growth, often 5 to 10 percent. Even a 5 percent annual increase makes a visible difference over a long period.'),
          ('Do all mutual funds offer step-up SIPs?', 'Most large fund houses and investment platforms offer a top-up or step-up option. Features differ, so check your platform for the frequency and the maximum increase allowed.'),
          ('Is a step-up SIP better than a flat SIP?', 'If you can afford the increases, it builds a larger corpus because more money stays invested for longer. If your income is uncertain, a flat SIP with occasional manual increases may be easier.'),
          ('Does step-up change the risk of my investment?', 'It does not change the market risk of the fund. It only changes how much you invest each year, which raises the rupee amount exposed to the market over time.')],
    rel=['sip-calculator', 'goal-sip-calculator', 'retirement-calculator'], guides=['guide-sip-step-up', 'guide-asset-allocation', 'guide-emergency-fund'])

# ------------------------------------------------------------------------------------------ LUMPSUM
lf = 500000 * 1.12 ** 10
add(slug='lumpsum-calculator', key='lumpsum', icon='lump', name='Lumpsum Calculator', short='One-time investment growth',
    title='Lumpsum Calculator: One-Time Investment Returns',
    desc='Lumpsum calculator to estimate the future value of a one-time investment in mutual funds, stocks or deposits, with a growth chart and the rule of 72.',
    fields=[F('p', 'Investment amount', 500000, 1000, 50000000, 1000, '₹'), F('r', 'Expected annual return', 12, 1, 30, .5, '%'), F('y', 'Time period', 10, 1, 40, 1, 'years')],
    intro=['A lump sum is a single investment made at one time, such as a bonus, maturity proceeds or the sale of an asset. This calculator estimates what that amount could become after a number of years if it compounds at a steady annual rate.',
           'Compounding means that returns earn returns. The longer the money stays invested, the more of the final value comes from growth rather than from your original capital. The chart makes that curve visible, and the rule-of-72 figure gives a quick feel for how long doubling takes.'],
    how=['The formula is <strong>FV = P × (1 + r)<sup>t</sup></strong>, where P is the amount invested, r is the annual return as a decimal and t is the number of years. The rule of 72 divides 72 by the annual return in percent to estimate the years needed to double the money.',
         'The tool assumes a constant return and no withdrawals, taxes or fees. In practice, mutual funds charge an expense ratio, and gains are taxed when you sell, so keep a margin when you plan.'],
    example=f'Investing ₹5,00,000 once at an assumed 12% a year for 10 years grows to about {inr(lf)}. The gain of {inr(lf - 500000)} is more than the original amount. At 12%, the rule of 72 suggests the money doubles roughly every 6 years.',
    who=['People who have received a bonus, inheritance or maturity amount and want to see what it could become.', 'Investors comparing a lump sum with a SIP for the same total money.', 'Anyone who wants a quick estimate before investing in a fund or a fixed-return product.'],
    mistakes=['Investing the whole amount in equity right before you need the money. For goals under five years, safer options usually make more sense.', 'Ignoring entry timing risk. If markets are high, consider staggering the investment through a systematic transfer plan.', 'Comparing a pre-tax figure with a post-tax figure when choosing between products.'],
    faqs=[('How is a lump sum different from a SIP?', 'A lump sum invests everything at once, while a SIP invests a fixed amount at regular intervals. A SIP reduces timing risk, whereas a lump sum has more time in the market.'),
          ('What is the rule of 72?', 'It is a shortcut: divide 72 by the annual return in percent to estimate the years needed to double your money. At 8 percent it takes about 9 years, and at 12 percent about 6 years.'),
          ('Can I use this for fixed deposits?', 'Yes, with the caveat that deposits usually compound quarterly. For precise bank-style figures, use our FD calculator.'),
          ('Is the return in this calculator guaranteed?', 'No. Only fixed-income products with stated rates offer predictable returns. Market-linked investments can earn more or less than the rate you enter.'),
          ('Should I invest a lump sum all at once?', 'There is no single right answer. Some investors split a large amount over three to twelve months to reduce the risk of investing at a market peak.')],
    rel=['sip-calculator', 'cagr-calculator', 'fd-calculator'], guides=['guide-mutual-fund-basics', 'guide-asset-allocation', 'guide-index-vs-active'])

# ------------------------------------------------------------------------------------------ GOAL
add(slug='goal-sip-calculator', key='goal', icon='goal', name='Goal SIP Calculator', short='Plan a SIP for a target',
    title='Goal SIP Calculator: Monthly Investment for a Target',
    desc='Goal-based SIP calculator that adjusts your target for inflation and tells you the monthly SIP needed for a house, education, wedding or any future cost.',
    fields=[F('g', 'Goal cost today', 2500000, 10000, 100000000, 10000, '₹'), F('y', 'Years to goal', 12, 1, 40, 1, 'years'), F('i', 'Expected inflation', 6, 0, 15, .5, '%'), F('r', 'Expected annual return', 11, 1, 30, .5, '%'), F('h', 'Savings already set aside', 100000, 0, 50000000, 5000, '₹')],
    intro=['Most financial goals have a price tag in today\'s money, but you will pay the price of the future. A college course that costs ₹25 lakh now will cost far more in twelve years. This calculator first inflates your goal to its future cost and then works out the monthly SIP that would build that amount.',
           'It also lets you count money you have already earmarked for the goal. The result is the monthly investment still required, which makes it easy to decide whether the goal is realistic or needs a longer timeline.'],
    how=['Future cost = Goal today × (1 + inflation)<sup>years</sup>. Existing savings are grown at the assumed return for the same period. The remaining gap is divided by the future value factor of a SIP, <strong>[((1 + i)<sup>n</sup> − 1) ÷ i] × (1 + i)</strong>, to give the monthly amount.',
         'Choose a return that matches the asset mix. Goals within three years should use a debt-fund or deposit rate, while goals beyond seven years can consider an equity-heavy mix with a realistic return assumption.'],
    example=f'A goal that costs ₹25,00,000 today, with 6% inflation, becomes about {inr(2500000 * 1.06 ** 12)} in 12 years. With ₹1,00,000 already saved and an 11% return, you would need a SIP of roughly {inr(((2500000 * 1.06 ** 12) - 100000 * 1.11 ** 12) / (sip_fv(1, 11, 12)))} a month.',
    who=['Parents planning for education or marriage.', 'Home buyers saving for a down payment.', 'Anyone with a big expense within 3 to 25 years.'],
    mistakes=['Ignoring inflation, which is the most common reason goals fall short.', 'Using a high equity return for a goal that is only two or three years away.', 'Mixing several goals into one pool, so no goal has a clear amount attached to it.'],
    faqs=[('Why does the calculator add inflation?', 'Because prices rise over time. A goal expressed in today\'s money understates the amount you will need, so the calculator converts it into the future price first.'),
          ('Which inflation rate should I use?', 'General inflation in India has averaged around 4 to 6 percent. Education and healthcare often rise faster, so use 8 to 10 percent for those goals.'),
          ('What if the SIP is more than I can afford?', 'You can extend the time, lower the goal, raise the return assumption modestly or use a step-up SIP. Try changing one input at a time to see its effect.'),
          ('Can I use this for retirement?', 'You can, but our retirement calculator is better because it also estimates how long the corpus must last after you stop working.'),
          ('Does it include tax on gains?', 'No. Tax rules differ by product and holding period, so reduce your return assumption slightly to account for tax and costs.')],
    rel=['sip-calculator', 'stepup-sip-calculator', 'inflation-calculator'], guides=['guide-sip-step-up', 'guide-asset-allocation', 'guide-emergency-fund'])

# ------------------------------------------------------------------------------------------ EMI
em = emi(5000000, 8.5, 240)
add(slug='emi-calculator', key='emi', icon='emi', name='EMI Calculator', short='Loan EMI and interest',
    title='EMI Calculator: Home, Car and Personal Loan EMI',
    desc='EMI calculator for home, car and personal loans. See monthly EMI, total interest, a yearly amortization table and how part-prepayments save interest.',
    fields=[F('p', 'Loan amount', 5000000, 10000, 100000000, 10000, '₹'), F('r', 'Interest rate (per year)', 8.5, 1, 30, .05, '%'), F('t', 'Loan tenure', 20, 1, 30, 1, 'years'), F('x', 'Extra monthly prepayment (optional)', 0, 0, 500000, 500, '₹')],
    intro=['An Equated Monthly Instalment, or EMI, is the fixed amount you pay every month to repay a loan. It covers both interest and a part of the principal. This calculator gives your EMI, the total interest you will pay and a year-by-year breakdown, for any home, car, education or personal loan.',
           'There is also an optional extra-prepayment box. Paying a little more each month can shorten the loan by years and save a large amount of interest, and the tool shows both effects.'],
    how=['The standard formula is <strong>EMI = P × i × (1 + i)<sup>n</sup> ÷ [(1 + i)<sup>n</sup> − 1]</strong>, where P is the loan amount, i is the monthly interest rate (annual rate ÷ 12 ÷ 100) and n is the number of months. Each month, interest is charged on the outstanding balance, and the rest of the EMI reduces the principal.',
         'In the early years most of the EMI goes to interest, which is why prepaying early saves the most. For floating-rate loans, your lender may change the rate and either your EMI or your tenure, so treat the output as a current-rate estimate.'],
    example=f'A home loan of ₹50,00,000 at 8.5% for 20 years has an EMI of about {inr(em)}. Over 240 months you would repay {inr(em * 240)}, of which {inr(em * 240 - 5000000)} is interest. Adding just ₹5,000 a month in prepayment cuts the tenure by several years and saves a substantial sum of interest.',
    who=['Borrowers comparing offers from different banks.', 'People deciding how much house or car they can afford.', 'Borrowers planning part-prepayments or a balance transfer.'],
    mistakes=['Looking only at the EMI and ignoring the total interest paid.', 'Stretching the tenure to lower the EMI without checking the extra cost.', 'Forgetting processing fees, insurance and prepayment rules, which can change the real cost.', 'Letting EMIs exceed 40 percent of monthly income, which strains the budget.'],
    faqs=[('How is my EMI calculated?', 'It is based on the loan amount, the interest rate and the tenure, using the reducing-balance formula shown above. Interest is charged only on the outstanding principal each month.'),
          ('Does a shorter tenure save money?', 'Yes. The EMI is higher, but total interest falls sharply because the principal is repaid sooner. Try 15 years instead of 20 to see the difference.'),
          ('What is a reasonable EMI-to-income ratio?', 'Lenders usually prefer total EMIs below 40 to 50 percent of income. Staying under 30 to 35 percent leaves more room for savings and emergencies.'),
          ('Are prepayment charges applicable?', 'For floating-rate home loans to individuals, RBI rules generally bar prepayment penalties. Fixed-rate and business loans may charge a fee, so read your agreement.'),
          ('Why is the interest share so high in the early years?', 'Interest is a percentage of the outstanding balance, which is highest at the start. As the balance falls, the interest part of each EMI shrinks and the principal part grows.')],
    rel=['income-tax-calculator', 'cagr-calculator', 'goal-sip-calculator'], guides=['guide-home-loan', 'guide-credit-score', 'guide-emergency-fund'])

# ------------------------------------------------------------------------------------------ PPF
pb = ppf(150000, 7.1, 15)
add(slug='ppf-calculator', key='ppf', icon='ppf', name='PPF Calculator', short='Tax-free PPF maturity',
    title='PPF Calculator: Maturity Amount and Interest',
    desc='PPF calculator for the Public Provident Fund. Estimate the maturity value of yearly deposits up to ₹1.5 lakh with the current rate and tax-free interest.',
    fields=[F('p', 'Yearly deposit', 150000, 500, 150000, 500, '₹'), F('r', 'Interest rate (per year)', 7.1, 4, 10, .1, '%'), F('y', 'Time period', 15, 15, 50, 1, 'years', '15 years is the minimum lock-in')],
    intro=['The Public Provident Fund is a long-term, government-backed savings scheme with a 15-year lock-in. Interest and maturity proceeds are exempt from income tax under the existing rules, which makes it popular among conservative savers. This calculator estimates how much a steady yearly deposit could grow.',
           'You can invest between ₹500 and ₹1.5 lakh in a financial year. The tool lets you change the deposit, the rate and the period, and extends beyond 15 years to show the effect of extending the account in blocks of five years.'],
    how=['Each year the balance is multiplied by (1 + rate) after the deposit is added, which is equivalent to depositing before the 5th of April. The formula in a loop form is <strong>Balance = (previous balance + deposit) × (1 + rate)</strong>. Interest in a real account is calculated monthly on the lowest balance between the 5th and the month end and credited yearly, so deposit timing matters.',
         'The government announces the PPF rate every quarter, so the actual maturity value can differ from this projection. Treat the output as a good estimate at a constant rate.'],
    example=f'Depositing the maximum ₹1,50,000 every year for 15 years at 7.1% gives a maturity value of about {inr(pb)}. You deposit {inr(150000 * 15)} in total, so about {inr(pb - 150000 * 15)} is tax-free interest.',
    who=['Risk-averse savers who want a safe, tax-free, long-term corpus.', 'Self-employed people without an employer retirement fund.', 'Parents building a debt allocation for long-term goals.'],
    mistakes=['Depositing after the 5th of the month, which can cost a month of interest.', 'Missing the minimum yearly deposit of ₹500, which makes the account inactive and requires a penalty to revive.', 'Putting all savings in PPF and ignoring growth assets needed to beat inflation.'],
    faqs=[('What is the current PPF interest rate?', 'The rate is set by the Government of India every quarter. This tool lets you enter the latest announced rate. Check the Ministry of Finance or India Post notification for the figure that applies today.'),
          ('Is PPF interest tax-free?', 'Under the current rules the interest earned and the maturity amount are exempt, and deposits qualify for the old-regime deduction under section 80C up to ₹1.5 lakh. Confirm current law before relying on this.'),
          ('Can I withdraw money before 15 years?', 'Partial withdrawals are allowed from the seventh financial year, subject to limits, and loans are available between the third and sixth year. Premature closure is allowed only in specified situations.'),
          ('What happens after 15 years?', 'You can close the account, or extend it in blocks of five years, with or without further deposits. The tool shows longer periods so you can see the effect.'),
          ('Can an NRI open a PPF account?', 'A new PPF account cannot be opened by an NRI, though an existing account can continue until maturity. Rules can change, so verify with your bank or post office.')],
    rel=['fd-calculator', 'nps-calculator', 'sip-calculator'], guides=['guide-ppf', 'guide-nps', 'guide-new-tax-regime'])

# ------------------------------------------------------------------------------------------ FD
fdm = fd(500000, 7, 5)
add(slug='fd-calculator', key='fd', icon='fd', name='FD Calculator', short='Fixed deposit maturity',
    title='FD Calculator: Fixed Deposit Maturity and Post-Tax Return',
    desc='Fixed deposit calculator with quarterly, monthly or yearly compounding. See maturity value, interest earned and your post-tax effective yield by tax slab.',
    fields=[F('p', 'Deposit amount', 500000, 1000, 100000000, 1000, '₹'), F('r', 'Interest rate (per year)', 7, 2, 12, .05, '%'), F('y', 'Tenure', 5, 1, 10, 1, 'years'), S('f', 'Compounding', [(4, 'Quarterly'), (12, 'Monthly'), (2, 'Half-yearly'), (1, 'Yearly')], 4), S('tx', 'Your tax slab', [(0, '0% (no tax)'), (5, '5%'), (10, '10%'), (20, '20%'), (30, '30%')], 30)],
    intro=['A fixed deposit pays a fixed rate of interest for a fixed period and is among the most familiar investments in India. This calculator shows how much a deposit will be worth at maturity under different compounding frequencies, and what is left after tax.',
           'The after-tax view matters because FD interest is added to your income and taxed at your slab rate. For someone in the 30 percent bracket, a 7 percent FD yields closer to 4.9 percent before cess, which changes how it compares with other options.'],
    how=['Maturity value = P × (1 + r ÷ q)<sup>q × t</sup>, where q is the number of compounding periods a year (4 for quarterly). Interest earned is maturity value minus principal. Post-tax yield reduces the interest by your slab rate and then converts the result into an effective annual rate.',
         'Banks quote rates per annum, and most compound quarterly. Senior-citizen rates, special tenures and cumulative versus payout options can change the result, so use the bank\'s own calculator for a final figure.'],
    example=f'A deposit of ₹5,00,000 at 7% for 5 years with quarterly compounding matures at about {inr(fdm)}, earning {inr(fdm - 500000)} in interest. For an investor in the 30% slab, tax on that interest is roughly {inr((fdm - 500000) * .3)}, so the post-tax yield is only about 4.9% a year.',
    who=['Savers who value certainty over higher but uncertain returns.', 'Senior citizens who need predictable income.', 'Investors parking money for goals under three years.'],
    mistakes=['Comparing FD rates without comparing post-tax returns.', 'Breaking an FD early, which usually attracts a penalty on the interest rate.', 'Keeping more than ₹5 lakh per bank without checking deposit-insurance limits (DICGC covers up to ₹5 lakh per depositor per bank).'],
    faqs=[('How is FD interest taxed?', 'Interest is added to your total income and taxed at your slab rate. Banks may deduct TDS when interest crosses a threshold in a year, and you can submit Form 15G or 15H if eligible.'),
          ('Which compounding is best?', 'More frequent compounding gives slightly more interest at the same quoted rate. Monthly compounding beats quarterly, though the gap is small.'),
          ('Are fixed deposits safe?', 'Deposits in scheduled banks are insured by DICGC up to ₹5 lakh per depositor per bank, covering principal and interest. Beyond that, safety depends on the bank.'),
          ('What is a tax-saving FD?', 'It is a five-year FD that qualifies for a deduction under section 80C in the old tax regime, up to ₹1.5 lakh. It has a lock-in with no premature withdrawal.'),
          ('Is FD better than a debt mutual fund?', 'They differ. FDs offer fixed returns and capital safety within insurance limits. Debt funds can offer flexibility but carry interest-rate and credit risk, and returns are not guaranteed.')],
    rel=['rd-calculator', 'ppf-calculator', 'inflation-calculator'], guides=['guide-emergency-fund', 'guide-asset-allocation', 'guide-ppf'])

# ------------------------------------------------------------------------------------------ RD
rdm = rd(5000, 6.8, 5)
add(slug='rd-calculator', key='rd', icon='rd', name='RD Calculator', short='Recurring deposit maturity',
    title='RD Calculator: Recurring Deposit Maturity Amount',
    desc='Recurring deposit calculator for India. Estimate maturity value from a monthly deposit with quarterly compounding, interest earned and total amount deposited.',
    fields=[F('p', 'Monthly deposit', 5000, 100, 500000, 100, '₹'), F('r', 'Interest rate (per year)', 6.8, 2, 12, .05, '%'), F('y', 'Tenure', 5, 1, 10, 1, 'years')],
    intro=['A recurring deposit lets you save a fixed amount every month and earn a fixed interest rate, much like a SIP but with a fixed interest rate. It suits people who want discipline and certainty and do not want exposure to market swings.',
           'This calculator estimates the maturity amount for a given monthly deposit, rate and tenure, using the quarterly compounding convention followed by Indian banks and post offices.'],
    how=['Each monthly instalment earns interest for the months remaining until maturity. The maturity value is the sum, for every instalment, of <strong>P × (1 + r ÷ 4)<sup>4 × (months remaining ÷ 12)</sup></strong>. The first instalment earns for the full tenure and the last for a single month.',
         'Banks round values differently and some use slightly different day-count rules, so the final figure on your receipt may differ by a small amount. Missing an instalment usually triggers a penalty.'],
    example=f'Depositing ₹5,000 every month for 5 years at 6.8% gives about {inr(rdm)} at maturity. You deposit {inr(5000 * 60)} and earn around {inr(rdm - 300000)} in interest.',
    who=['First-time savers building a habit.', 'People saving for a planned expense in one to five years.', 'Conservative investors who prefer a fixed, predictable interest rate.'],
    mistakes=['Choosing an RD for a long goal where equity or PPF could do better after inflation.', 'Missing instalments and paying penalties.', 'Forgetting that RD interest is taxable and may attract TDS.'],
    faqs=[('How is RD different from FD?', 'In an FD you deposit a lump sum once, while in an RD you deposit a fixed amount every month. Both pay fixed rates, but an RD builds a corpus gradually.'),
          ('Is the interest on RD taxable?', 'Yes. RD interest is added to your income and taxed at your slab rate, and TDS may apply above the prescribed limits.'),
          ('Can I close an RD early?', 'Most banks allow premature closure with a lower interest rate. Check your bank\'s terms, as penalties vary.'),
          ('What if I miss a monthly deposit?', 'Banks usually charge a small penalty per ₹100 for each late instalment. Missing too many instalments may lead to account closure.'),
          ('Is a SIP better than an RD?', 'A SIP in equity funds can earn more over the long term but is not guaranteed. An RD gives certainty. Many people use both for different goals.')],
    rel=['fd-calculator', 'sip-calculator', 'ppf-calculator'], guides=['guide-emergency-fund', 'guide-asset-allocation', 'guide-ppf'])

# ------------------------------------------------------------------------------------------ NPS
nfv = sip_fv(10000, 10, 30)
add(slug='nps-calculator', key='nps', icon='nps', name='NPS Calculator', short='Pension and lump sum',
    title='NPS Calculator: Retirement Corpus and Monthly Pension',
    desc='National Pension System calculator that estimates retirement corpus, lump sum and monthly pension from your contribution, age, return and annuity choices.',
    fields=[F('p', 'Monthly contribution', 10000, 500, 300000, 500, '₹'), F('a', 'Your current age', 30, 18, 65, 1, 'years'), F('ra', 'Retirement age', 60, 40, 75, 1, 'years'), F('r', 'Expected annual return', 10, 4, 15, .5, '%'), F('an', 'Share used to buy annuity', 40, 40, 100, 5, '%'), F('ar', 'Expected annuity rate', 6, 3, 9, .25, '%')],
    intro=['The National Pension System is a market-linked retirement scheme regulated by PFRDA. Your contributions are invested in equity, corporate bonds and government securities, and at retirement you receive part of the corpus as a lump sum and use the rest to buy an annuity that pays a monthly pension.',
           'This calculator projects the corpus and a rough pension based on your inputs. It helps you see how starting early, contributing more or choosing a higher annuity share changes the outcome.'],
    how=['The corpus is computed like a SIP: <strong>FV = P × [((1 + i)<sup>n</sup> − 1) ÷ i] × (1 + i)</strong>, with monthly rate i and n months until retirement. The annuity amount is the chosen percentage of the corpus. Monthly pension = annuity amount × annuity rate ÷ 12. The remainder is the lump sum.',
         'The actual return depends on your asset allocation and fund manager. Annuity rates depend on the provider and your pension plan. The tool uses constant assumptions for simplicity.'],
    example=f'A 30-year-old contributing ₹10,000 a month until 60 at an assumed 10% return could build about {inr(nfv)}. If 40% buys an annuity at 6%, the pension would be about {inr(nfv * .4 * .06 / 12)} a month and the lump sum about {inr(nfv * .6)}.',
    who=['Salaried and self-employed people planning retirement income.', 'Taxpayers using the extra NPS deduction available under the old regime.', 'Investors who want a low-cost, disciplined retirement product.'],
    mistakes=['Starting late. Ten extra years of contributions can double the corpus.', 'Ignoring asset allocation. A very conservative mix may not beat inflation.', 'Assuming the pension will keep pace with inflation. Standard annuities are fixed.'],
    faqs=[('How much of the NPS corpus must buy an annuity?', 'At least 40 percent of the corpus on retirement at 60 must be used to buy an annuity, subject to current PFRDA rules. The rest can be taken as a lump sum.'),
          ('Is NPS withdrawal taxable?', 'The lump sum within the permitted limit is generally tax-free, while the pension is taxable as income. Rules can change, so confirm the current provisions.'),
          ('What are the tax benefits of NPS?', 'Under the old regime, contributions qualify for deductions under section 80CCD(1), 80CCD(1B) and employer contributions under 80CCD(2). The new regime allows only the employer contribution deduction.'),
          ('Can I exit NPS before 60?', 'Premature exit is allowed with conditions, and a larger part of the corpus must buy an annuity. Partial withdrawals are allowed for specific purposes after three years.'),
          ('Which NPS fund choice is better, active or auto?', 'Active choice gives you control over equity share up to a limit. Auto choice reduces equity as you age. Pick based on your risk tolerance and years left.')],
    rel=['retirement-calculator', 'ppf-calculator', 'income-tax-calculator'], guides=['guide-nps', 'guide-new-tax-regime', 'guide-asset-allocation'])

# ------------------------------------------------------------------------------------------ TAX
add(slug='income-tax-calculator', key='tax', icon='tax', name='Income Tax Calculator', short='Old vs new regime',
    title='Income Tax Calculator: Old vs New Regime Comparison',
    desc='Compare income tax under the old and new regimes for salaried and self-employed taxpayers, with deductions, rebate, surcharge, cess and monthly tax.',
    fields=[F('g', 'Gross annual income', 1500000, 0, 100000000, 10000, '₹'), S('s', 'Income type', [(1, 'Salaried (standard deduction)'), (0, 'Self-employed / other')], 1), F('c', '80C deductions (old regime)', 150000, 0, 150000, 5000, '₹'), F('d', '80D health insurance (old regime)', 25000, 0, 100000, 1000, '₹'), F('h', 'Home loan interest (old regime)', 0, 0, 200000, 5000, '₹'), F('hra', 'HRA exemption (old regime)', 0, 0, 5000000, 5000, '₹'), F('n2', 'NPS 80CCD(1B) (old regime)', 0, 0, 50000, 5000, '₹'), F('n1', 'Employer NPS 80CCD(2) (both regimes)', 0, 0, 1000000, 5000, '₹'), F('o', 'Other old-regime deductions', 0, 0, 5000000, 5000, '₹')],
    intro=['Every year taxpayers must choose between the old and new income tax regimes, and the better choice depends on how many deductions you can claim. This calculator works out your tax under both and tells you which is cheaper, so you can decide at the start of the year rather than at the last minute.',
           'The new regime has lower slab rates and few deductions, while the old regime has higher rates but lets you subtract investments and expenses such as 80C, 80D, HRA and home loan interest. Enter your deductions and compare the totals side by side, including cess and monthly tax.'],
    how=['The tool applies the slabs shown below the result. In the new regime, a standard deduction of ₹75,000 for salaried individuals and an employer NPS deduction are subtracted, a rebate makes tax nil up to ₹12 lakh of taxable income, and marginal relief limits tax just above that. In the old regime, a ₹50,000 standard deduction and your declared deductions are subtracted, and a rebate applies up to ₹5 lakh of taxable income. Health and education cess of 4% is added, and surcharge is applied on high incomes.',
         'Capital gains, lottery winnings, business-specific provisions, and exact HRA computation are not modelled. Enter your final HRA exemption as a number. Tax laws change in each Budget, so confirm slabs and limits on the Income Tax Department website or with a chartered accountant.'],
    example='For a salaried person earning ₹15,00,000 with ₹1,50,000 under 80C and ₹25,000 under 80D, the new regime taxes the income after a ₹75,000 standard deduction, while the old regime subtracts about ₹2,25,000 in deductions. Run the numbers above to see which one wins, and then change the 80C amount to find the point where the old regime becomes better.',
    who=['Salaried employees choosing a regime for TDS declaration.', 'Freelancers and professionals estimating advance tax.', 'Anyone checking how much extra investing in deductions really saves.'],
    mistakes=['Choosing the old regime out of habit without comparing it with the new regime.', 'Claiming deductions you cannot document.', 'Forgetting advance tax due dates when income is not under TDS.', 'Ignoring surcharge for high incomes.'],
    faqs=[('Which tax regime is better for me?', 'If your deductions are small, the new regime usually costs less. If you claim large deductions such as HRA, home loan interest and 80C, the old regime can win. The calculator compares both for your numbers.'),
          ('Can I switch regimes every year?', 'Salaried taxpayers can choose a regime each year. Individuals with business income have limited options to switch back once they leave the old regime. Check the rules for your category.'),
          ('Is the standard deduction available in both regimes?', 'Yes for salaried taxpayers, but the amount differs: ₹75,000 in the new regime and ₹50,000 in the old regime, under the rules this tool uses.'),
          ('What is the rebate under section 87A?', 'It is a reduction that can bring tax to zero if taxable income is below a limit. The limit differs between regimes, and the tool applies the version shown in the note.'),
          ('Does this include capital gains tax?', 'No. Long-term and short-term capital gains have special rates and are not part of this slab calculator. See our capital gains guide for the rules.')],
    rel=['nps-calculator', 'ppf-calculator', 'emi-calculator'], guides=['guide-new-tax-regime', 'guide-capital-gains-tax', 'guide-nps'])

# ------------------------------------------------------------------------------------------ RETIREMENT
add(slug='retirement-calculator', key='retire', icon='retire', name='Retirement Calculator', short='How much corpus you need',
    title='Retirement Calculator: How Much Corpus Do You Need?',
    desc='Retirement planning calculator that inflates your expenses, estimates the corpus needed for your retirement years and the monthly SIP to reach it.',
    fields=[F('a', 'Current age', 30, 18, 70, 1, 'years'), F('ra', 'Retirement age', 60, 40, 75, 1, 'years'), F('le', 'Plan until age', 85, 60, 100, 1, 'years'), F('e', 'Monthly expenses today', 50000, 5000, 1000000, 1000, '₹'), F('i', 'Expected inflation', 6, 2, 12, .5, '%'), F('r', 'Return before retirement', 11, 4, 18, .5, '%'), F('rp', 'Return after retirement', 7, 3, 12, .5, '%'), F('h', 'Retirement savings so far', 500000, 0, 100000000, 10000, '₹')],
    intro=['Retirement planning answers one question: how much money do you need on the day you stop working so that it lasts for the rest of your life? This calculator inflates your current expenses to the value they will have at retirement, then finds the corpus that can fund them for the years you choose.',
           'It also shows the monthly SIP that closes the gap between what you have and what you need, so the plan turns into a clear action. Try different retirement ages and return assumptions to see which levers matter most.'],
    how=['Expenses at retirement = monthly expenses × 12 × (1 + inflation)<sup>years to retire</sup>. The corpus needed is the present value of a growing stream of withdrawals, using the real return (1 + return after retirement) ÷ (1 + inflation) − 1, for the number of retirement years. Existing savings are grown at the pre-retirement return, and the gap is converted to a monthly SIP.',
         'This is a planning model, not a guarantee. A longer life, higher inflation in healthcare or a market crash early in retirement could require more. Keep a safety margin and review the plan every year.'],
    example='A 30-year-old who spends ₹50,000 a month today, expects 6% inflation, retires at 60 and plans to age 85 will see first-year expenses of around ₹34 lakh at retirement. Use the calculator above to see the corpus this implies and the SIP that gets you there, then test what happens if you retire at 55 or 65.',
    who=['Professionals in their 20s, 30s and 40s who want a number to aim for.', 'People deciding whether early retirement is realistic.', 'Couples planning joint expenses and healthcare costs.'],
    mistakes=['Underestimating lifespan. Planning to age 85 or 90 is safer than 75.', 'Ignoring healthcare inflation, which often exceeds general inflation.', 'Counting on a house as retirement income without a plan to unlock its value.', 'Not reviewing the plan after big life events.'],
    faqs=[('How much money do I need to retire in India?', 'It depends on your lifestyle, city, family and health costs. A common rule of thumb is a corpus of 25 to 30 times your first-year retirement expenses, which the calculator refines with inflation and return assumptions.'),
          ('What return should I assume after retirement?', 'A conservative mix of debt and some equity might earn 6 to 8 percent. Use a lower figure if you plan to keep money mostly in deposits.'),
          ('Should I include pensions and rent?', 'Yes. If you expect a pension or rental income, subtract it from your monthly expense figure, since those sources reduce the corpus you need.'),
          ('Is early retirement realistic?', 'It requires a higher savings rate and a larger corpus because the money must last longer. Try retiring at 50 in the tool and compare the SIP needed.'),
          ('How often should I review my retirement plan?', 'At least once a year, and after changes in income, expenses, family or markets. Small corrections made early are easier than large ones made late.')],
    rel=['nps-calculator', 'swp-calculator', 'inflation-calculator'], guides=['guide-nps', 'guide-asset-allocation', 'guide-insurance'])

# ------------------------------------------------------------------------------------------ SWP
sp, sb2, sm = swp(5000000, 8, 30000, 20)
add(slug='swp-calculator', key='swp', icon='swp', name='SWP Calculator', short='Regular income from a corpus',
    title='SWP Calculator: Systematic Withdrawal Plan Planner',
    desc='SWP calculator to see how long a corpus lasts when you withdraw a fixed monthly amount, with an optional yearly increase and a year-wise balance table.',
    fields=[F('p', 'Starting corpus', 5000000, 10000, 500000000, 10000, '₹'), F('w', 'Monthly withdrawal', 30000, 500, 2000000, 500, '₹'), F('r', 'Expected annual return', 8, 1, 20, .5, '%'), F('y', 'Time period', 20, 1, 40, 1, 'years'), F('g', 'Yearly increase in withdrawal', 0, 0, 15, 1, '%')],
    intro=['A Systematic Withdrawal Plan, or SWP, lets you redeem a fixed amount from a mutual fund every month. It is a popular way to create a regular income from a corpus while the remaining money stays invested. This calculator shows whether your withdrawals are sustainable.',
           'It reports how much you will withdraw in total, how much is left at the end and, if the money runs out early, exactly when. You can add a yearly increase to model inflation-linked withdrawals.'],
    how=['Each month the balance first grows by the monthly return (annual return ÷ 12), then the withdrawal is deducted. If a yearly increase is set, the withdrawal rises by that percent at the end of every twelfth month. The loop continues until the chosen period ends or the balance reaches zero.',
         'Real returns fluctuate and tax applies on the gains part of each redemption, so a sustainable withdrawal rate is usually lower than a simple average-return model suggests. A common planning guide is to withdraw no more than 4 to 5 percent of the corpus in the first year.'],
    example=f'A corpus of ₹50,00,000 with a ₹30,000 monthly withdrawal at an assumed 8% return for 20 years pays out {inr(sp)} in total and leaves about {inr(sb2)}. That withdrawal is about 7.2% of the corpus a year, which is aggressive; reducing it to ₹20,000 makes the corpus far more durable.',
    who=['Retirees who want a monthly income from mutual funds.', 'Investors converting a lump sum into a regular cash flow.', 'Anyone comparing SWP with interest from deposits.'],
    mistakes=['Withdrawing too much in the early years, which can exhaust the corpus.', 'Using an equity-heavy fund when you need stable income and cannot absorb a downturn.', 'Forgetting taxes and exit loads on redemptions.'],
    faqs=[('What is a safe withdrawal rate?', 'Many planners use 4 to 5 percent of the starting corpus per year, adjusted for inflation. A lower rate gives a higher chance that the money lasts.'),
          ('Is SWP better than a dividend plan?', 'SWP gives you control over the amount and timing, and only the gains part of each withdrawal is taxed. Dividends are unpredictable and taxed at your slab rate.'),
          ('How is SWP taxed?', 'Each withdrawal is treated as a redemption, so capital gains tax applies to the gain portion based on the fund type and holding period. See our capital gains guide.'),
          ('What if the market falls early?', 'Poor returns in the first years hurt the most, because you sell units at low prices. A buffer in debt funds or deposits reduces this sequence risk.'),
          ('Can I increase my withdrawal every year?', 'Yes. Use the yearly increase field to model inflation-linked income and see how the corpus changes.')],
    rel=['retirement-calculator', 'fd-calculator', 'inflation-calculator'], guides=['guide-capital-gains-tax', 'guide-mutual-fund-basics', 'guide-asset-allocation'])

# ------------------------------------------------------------------------------------------ CAGR
add(slug='cagr-calculator', key='cagr', icon='cagr', name='CAGR Calculator', short='Compound annual growth rate',
    title='CAGR Calculator: Compound Annual Growth Rate',
    desc='CAGR calculator to find the compound annual growth rate of an investment, stock or business from start value, end value and years, with doubling time.',
    fields=[F('i', 'Initial value', 100000, 1, 1000000000, 1000, '₹'), F('f', 'Final value', 250000, 1, 10000000000, 1000, '₹'), F('y', 'Number of years', 7, 1, 50, .5, 'years')],
    intro=['Compound Annual Growth Rate, or CAGR, is the steady yearly rate at which an investment would have grown from its starting value to its ending value. It smooths out ups and downs, which makes it the standard way to compare funds, stocks, property and business revenue.',
           'Enter the starting value, the ending value and the number of years, and the calculator returns the CAGR, the absolute return and the doubling time. It does not work for investments with several cash flows; use XIRR for SIPs.'],
    how=['The formula is <strong>CAGR = (Final ÷ Initial)<sup>1 ÷ years</sup> − 1</strong>. Absolute return is (Final − Initial) ÷ Initial. Doubling time is approximated as 72 ÷ CAGR.',
         'CAGR hides volatility. Two investments can have the same CAGR while one swings wildly and the other grows smoothly. Always look at risk and the period chosen, because start and end dates can change CAGR dramatically.'],
    example='An investment that grows from ₹1,00,000 to ₹2,50,000 in 7 years has an absolute return of 150% but a CAGR of about 14%. The CAGR is the figure to compare with a 7% fixed deposit or a 12% index return.',
    who=['Investors comparing mutual funds, stocks or gold over different periods.', 'Business owners tracking revenue or profit growth.', 'Students learning how compounding works.'],
    mistakes=['Comparing CAGR over different time periods.', 'Using CAGR for SIPs, where money goes in at different times.', 'Cherry-picking start dates that flatter the result.'],
    faqs=[('What is a good CAGR?', 'It depends on the asset. Fixed deposits earn around 6 to 7 percent, equity indices have delivered low-teens CAGR over long periods and individual stocks vary widely.'),
          ('How is CAGR different from absolute return?', 'Absolute return is the total percentage change, ignoring time. CAGR converts it into a yearly rate, making investments over different periods comparable.'),
          ('Can CAGR be negative?', 'Yes. If the final value is lower than the initial value, CAGR is negative, which shows the average yearly loss.'),
          ('Should I use CAGR or XIRR?', 'Use CAGR for a single investment and a single end value. Use XIRR when you invest or withdraw at several dates, like a SIP.'),
          ('Does CAGR include dividends?', 'Only if the final value includes them. For a stock, use the total return value including reinvested dividends to compare fairly.')],
    rel=['lumpsum-calculator', 'sip-calculator', 'inflation-calculator'], guides=['guide-index-vs-active', 'guide-mutual-fund-basics', 'guide-read-financials'])

# ------------------------------------------------------------------------------------------ INFLATION
add(slug='inflation-calculator', key='inflation', icon='inflation', name='Inflation Calculator', short='Future cost and purchasing power',
    title='Inflation Calculator: Future Cost and Purchasing Power',
    desc='Inflation calculator that shows what an amount will cost in the future and how much purchasing power your money loses over time at a chosen inflation rate.',
    fields=[F('p', 'Amount today', 100000, 100, 1000000000, 1000, '₹'), F('i', 'Inflation rate', 6, 0, 20, .25, '%'), F('y', 'Number of years', 15, 1, 50, 1, 'years')],
    intro=['Inflation is the steady rise in prices. It quietly reduces what your money can buy, which is why cash kept idle for years loses value even when the balance does not change. This calculator shows the future cost of something you buy today and the purchasing power of today\'s money in the future.',
           'Use it to test savings goals, understand why returns must beat inflation and to explain to family why saving in a plain savings account is not enough for long goals.'],
    how=['Future cost = amount × (1 + inflation)<sup>years</sup>. Purchasing power of today\'s amount = amount ÷ (1 + inflation)<sup>years</sup>. The loss of purchasing power is 1 minus the ratio of the two.',
         'Official consumer inflation in India has moved between about 2 and 8 percent in recent years, with food and fuel swings. Your personal inflation can be higher if your spending is weighted toward education, healthcare or rent.'],
    example=f'At 6% inflation, something that costs ₹1,00,000 today will cost about {inr(100000 * 1.06 ** 15)} in 15 years. Put differently, ₹1,00,000 kept for 15 years will only buy what about {inr(100000 / 1.06 ** 15)} buys today.',
    who=['Anyone planning for goals more than three years away.', 'Retirees checking how long a fixed income will stay adequate.', 'Students of economics and personal finance.'],
    mistakes=['Comparing a fixed return to inflation without adjusting for tax.', 'Assuming one inflation rate applies to every expense.', 'Leaving emergency money in a plain account for many years without any growth.'],
    faqs=[('What inflation rate should I use?', 'For general planning, 5 to 6 percent is a common assumption in India. Use 8 to 10 percent for education and healthcare.'),
          ('What is real return?', 'Real return is your investment return minus inflation. A 7 percent return with 6 percent inflation gives a real return of only about 1 percent before tax.'),
          ('Why do prices rise every year?', 'Rising demand, higher costs of production, wages, currency changes and supply shocks all push prices up over time. Central banks aim to keep inflation in a target band.'),
          ('How can I beat inflation?', 'Long-term investments such as equity, real estate and inflation-linked bonds have historically outpaced inflation, though with risk. Short-term safe products often barely keep up.'),
          ('Does inflation affect loans?', 'Yes. Inflation reduces the real value of fixed EMIs over time, which can make long fixed-rate loans cheaper in real terms as incomes rise.')],
    rel=['goal-sip-calculator', 'retirement-calculator', 'fd-calculator'], guides=['guide-asset-allocation', 'guide-emergency-fund', 'guide-geopolitics'])

BY_SLUG = {c['slug']: c for c in CALCS}
