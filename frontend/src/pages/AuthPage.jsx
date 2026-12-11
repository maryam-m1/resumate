import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth.jsx'
import { Logo } from '../components/Layout.jsx'
import MarkSheet from '../components/MarkSheet.jsx'
import { ErrorNote, TextField } from '../components/ui.jsx'

const row = (label, status) => ({
  skill: label,
  label,
  importance: 'Required',
  weight: 2,
  status,
  method: status === 'Matched' ? 'Exact' : 'None',
  points: status === 'Matched' ? 2 : 0,
})

const sample = {
  score: 60,
  points: 6,
  totalWeight: 10,
  requirements: [
    row('Python', 'Matched'),
    row('Django', 'Missing'),
    row('REST API', 'Missing'),
    row('SQL', 'Matched'),
    row('Git', 'Matched'),
  ],
}

export default function AuthPage({ mode }) {
  const isSignup = mode === 'signup'
  const { login, signup } = useAuth()
  const navigate = useNavigate()
  const [values, setValues] = useState({ name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const [isBusy, setIsBusy] = useState(false)
  const set = (key) => (value) => setValues((current) => ({ ...current, [key]: value }))

  const submit = async (event) => {
    event.preventDefault()
    setIsBusy(true)
    setError('')
    try {
      await (isSignup ? signup(values) : login({ email: values.email, password: values.password }))
      navigate('/', { replace: true })
    } catch (failure) {
      setError(failure.message)
      setIsBusy(false)
    }
  }

  return (
    <main className="grid min-h-screen lg:grid-cols-[1.25fr_1fr]">
      <section className="order-2 px-5 py-10 sm:px-12 lg:order-1 lg:py-14">
        <Logo className="text-ink" />
        <h1 className="mt-8 max-w-xl lg:mt-12">Get your resume marked before the employer does it.</h1>
        <p className="mb-8 mt-4 max-w-xl text-lg text-quiet">
          Upload your resume, paste a job post, and see which skills match, which are missing and what to fix first.
        </p>
        <div className="max-w-2xl">
          <MarkSheet match={sample} title="Python Developer internship" company="Example report" />
        </div>
      </section>
      <section className="order-1 flex items-center bg-white px-5 py-10 sm:px-12 lg:order-2 lg:border-l lg:border-rule">
        <form onSubmit={submit} className="mx-auto grid w-full max-w-sm gap-5">
          <h2 className="text-2xl">{isSignup ? 'Create your account' : 'Log in'}</h2>
          {isSignup && <TextField label="Full name" value={values.name} onChange={set('name')} autoComplete="name" required minLength={2} maxLength={80} />}
          <TextField label="Email" type="email" value={values.email} onChange={set('email')} autoComplete="email" required />
          <TextField
            label="Password"
            type="password"
            hint={isSignup ? 'At least 8 characters' : undefined}
            value={values.password}
            onChange={set('password')}
            autoComplete={isSignup ? 'new-password' : 'current-password'}
            required
            minLength={isSignup ? 8 : 1}
            maxLength={72}
          />
          <ErrorNote>{error}</ErrorNote>
          <button type="submit" className="btn btn-main" disabled={isBusy}>{isSignup ? 'Create account' : 'Log in'}</button>
          <p className="text-quiet">
            {isSignup ? 'Already have an account? ' : 'New to RESUMATE? '}
            <Link className="link" to={isSignup ? '/login' : '/signup'}>{isSignup ? 'Log in' : 'Create an account'}</Link>
          </p>
        </form>
      </section>
    </main>
  )
}
