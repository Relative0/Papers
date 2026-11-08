import { observableAnswersCourse } from './observable-answers-course';
import lessons from './courses/correspondence-matrices.json';
import resources from './courses/correspondence-matrices-resources.json';
import { proltCourse } from './prolt-course';
import { advancedCmCourse } from './advanced-cm-course';
import { beingAndBecomingSeries } from './being-and-becoming';

export const cmCourse = {
  slug: 'correspondence-matrices',
  title: 'Correspondence Matrices: From Logic to Code',
  description: 'Build, transform and verify Boolean rules with correspondence matrices, then use them in Python.',
  href: '/learn/correspondence-matrices/',
  mediaBase: 'https://media.b-theory.com/learn/correspondence-matrices/v12/lessons',
  lessons,
  resources,
};

export function durationLabel(seconds: number) {
  const rounded = Math.round(seconds);
  return `${Math.floor(rounded / 60)}:${String(rounded % 60).padStart(2, '0')}`;
}

export const courseRoutes = [
  observableAnswersCourse.href,
  ...observableAnswersCourse.lessons.map((lesson) => `${observableAnswersCourse.href}${lesson.id}/`),
  '/learn/', beingAndBecomingSeries.href,
  ...beingAndBecomingSeries.lessons.map((lesson) => `${beingAndBecomingSeries.href}${lesson.id}/`), cmCourse.href,
  ...lessons.map((lesson) => `${cmCourse.href}${lesson.id}/`),
  ...resources.map((resource) => `${cmCourse.href}${resource.id}/`),
  proltCourse.href,
  ...proltCourse.lessons.map((lesson) => `${proltCourse.href}${lesson.id}/`),
  advancedCmCourse.href,
  ...advancedCmCourse.lessons.map((lesson) => `${advancedCmCourse.href}${lesson.id}/`),
];
